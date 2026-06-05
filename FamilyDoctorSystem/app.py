from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os
import xml.etree.ElementTree as ET

# Initialize the Flask application
app = Flask(__name__)

# Secret key for session management. In a real app keep this secret and out of source control.
app.secret_key = 'replace_this_with_a_random_secret_key'

# Path to the SQLite database file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'database.db')
XML_PATH = os.path.join(BASE_DIR, 'doctor.xml')


def get_db_connection():
    """
    Connect to the SQLite database and return the connection object.

    Why: Centralized function so we can change DB connection details in one place.
    How: Uses sqlite3.connect and sets row_factory to sqlite3.Row for dict-like access.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def read_credentials_from_xml():
    """
    Read doctor credentials from the XML file.

    Why: Authentication must use XML per project requirements.
    How: Parses `doctor.xml` and returns a dict with username and password.
    """
    tree = ET.parse(XML_PATH)
    root = tree.getroot()
    username = root.find('username').text if root.find('username') is not None else ''
    password = root.find('password').text if root.find('password') is not None else ''
    return {'username': username, 'password': password}


def login_required(route_function):
    """
    Simple decorator to protect routes that require authentication.

    Why: Prevent unauthenticated users from accessing dashboard routes.
    How: Checks Flask `session` for 'user' and redirects to login if missing.
    """
    from functools import wraps

    @wraps(route_function)
    def wrapped_function(*args, **kwargs):
        if 'user' not in session:
            # User not logged in; redirect to login page
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return route_function(*args, **kwargs)

    return wrapped_function


@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    Login route for doctor authentication.

    Why: Allow only the doctor with credentials in `doctor.xml` to access the system.
    How: On POST, reads values from form, compares with XML credentials, and creates a session.
    """
    # If the user is already logged in, send them to the dashboard
    if 'user' in session:
        return redirect(url_for('dashboard'))

    error = None
    if request.method == 'POST':
        # Read username and password entered in login form
        form_username = request.form.get('username', '').strip()
        form_password = request.form.get('password', '').strip()

        # Read credentials from XML
        creds = read_credentials_from_xml()

        # Validate credentials
        if form_username == creds['username'] and form_password == creds['password']:
            # Credentials match: create session and redirect to dashboard
            session['user'] = form_username
            flash('Login successful. Welcome!', 'success')
            return redirect(url_for('dashboard'))
        else:
            # Credentials do not match: show error
            error = 'Invalid username or password.'

    # Render the login template with any error message
    return render_template('login.html', error=error)


@app.route('/logout')
def logout():
    """
    Logout route to destroy the session and redirect to login.

    Why: Provide a way for the doctor to securely end the session.
    How: Clears `session` and redirects to the login page.
    """
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required
def dashboard():
    """
    Dashboard displays appointments and provides search functionality.

    Why: Main interface for viewing, searching, editing, and deleting appointments.
    How: Optionally accepts a `q` GET parameter to search by patient name or phone.
    """
    # Get search query from URL parameters
    q = request.args.get('q', '').strip()

    conn = get_db_connection()
    try:
        if q:
            # If a search query is provided, search by patient_name or phone using LIKE
            like_q = f"%{q}%"
            appointments = conn.execute(
                "SELECT * FROM appointments WHERE patient_name LIKE ? OR phone LIKE ? ORDER BY appointment_date, appointment_time",
                (like_q, like_q)
            ).fetchall()
        else:
            # No search: return all appointments ordered by date/time
            appointments = conn.execute(
                "SELECT * FROM appointments ORDER BY appointment_date, appointment_time"
            ).fetchall()
    finally:
        conn.close()

    # Render the dashboard template with the appointments list and current search term
    return render_template('dashboard.html', appointments=appointments, q=q)


def validate_appointment_form(form):
    """
    Validate the appointment form fields.

    Why: Ensure data integrity before inserting/updating the database.
    How: Checks each field and returns a list of error messages (empty if valid).
    """
    errors = []

    patient_name = form.get('patient_name', '').strip()
    phone = form.get('phone', '').strip()
    health_card = form.get('health_card', '').strip()
    appointment_date = form.get('appointment_date', '').strip()
    appointment_time = form.get('appointment_time', '').strip()

    # Patient name validation: cannot be empty
    if not patient_name:
        errors.append('Patient name is required.')

    # Phone validation: cannot be empty, must be digits and at least 10 digits
    if not phone:
        errors.append('Phone number is required.')
    elif not phone.isdigit():
        errors.append('Phone number must contain only digits.')
    elif len(phone) < 10:
        errors.append('Phone number must be at least 10 digits long.')

    # Health card validation: cannot be empty
    if not health_card:
        errors.append('Health card ID is required.')

    # Appointment date/time validation: required
    if not appointment_date:
        errors.append('Appointment date is required.')
    if not appointment_time:
        errors.append('Appointment time is required.')

    return errors


@app.route('/add', methods=['GET', 'POST'])
@login_required
def add_appointment():
    """
    Add appointment page and handler.

    Why: Allows the doctor to add new patient appointments.
    How: On POST validates input and inserts a new row into `appointments`.
    """
    if request.method == 'POST':
        # Validate form data
        errors = validate_appointment_form(request.form)

        if errors:
            # Validation failed: show form again with errors
            return render_template('add_appointment.html', errors=errors, form=request.form)

        # Extract values safely
        patient_name = request.form['patient_name'].strip()
        phone = request.form['phone'].strip()
        health_card = request.form['health_card'].strip()
        appointment_date = request.form['appointment_date'].strip()
        appointment_time = request.form['appointment_time'].strip()
        reason = request.form.get('reason', '').strip()

        # Insert into database using parameterized query to prevent SQL injection
        conn = get_db_connection()
        try:
            conn.execute(
                "INSERT INTO appointments (patient_name, phone, health_card, appointment_date, appointment_time, reason) VALUES (?, ?, ?, ?, ?, ?)",
                (patient_name, phone, health_card, appointment_date, appointment_time, reason)
            )
            conn.commit()
        finally:
            conn.close()

        flash('Appointment added successfully.', 'success')
        return redirect(url_for('dashboard'))

    # GET: render empty form
    return render_template('add_appointment.html', errors=None, form=None)


@app.route('/edit/<int:appointment_id>', methods=['GET', 'POST'])
@login_required
def edit_appointment(appointment_id):
    """
    Edit appointment page and handler.

    Why: Allow updating appointment details when corrections are needed.
    How: Loads existing record into the form; on POST validates and updates the DB.
    """
    conn = get_db_connection()
    try:
        appointment = conn.execute('SELECT * FROM appointments WHERE id = ?', (appointment_id,)).fetchone()
    finally:
        conn.close()

    if appointment is None:
        flash('Appointment not found.', 'danger')
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        # Validate submitted form
        errors = validate_appointment_form(request.form)
        if errors:
            return render_template('edit_appointment.html', errors=errors, form=request.form, appointment=appointment)

        # Extract values
        patient_name = request.form['patient_name'].strip()
        phone = request.form['phone'].strip()
        health_card = request.form['health_card'].strip()
        appointment_date = request.form['appointment_date'].strip()
        appointment_time = request.form['appointment_time'].strip()
        reason = request.form.get('reason', '').strip()

        # Update the appointment
        conn = get_db_connection()
        try:
            conn.execute(
                "UPDATE appointments SET patient_name = ?, phone = ?, health_card = ?, appointment_date = ?, appointment_time = ?, reason = ? WHERE id = ?",
                (patient_name, phone, health_card, appointment_date, appointment_time, reason, appointment_id)
            )
            conn.commit()
        finally:
            conn.close()

        flash('Appointment updated successfully.', 'success')
        return redirect(url_for('dashboard'))

    # GET: render form pre-filled with appointment data
    return render_template('edit_appointment.html', appointment=appointment, errors=None, form=None)


@app.route('/delete/<int:appointment_id>', methods=['GET', 'POST'])
@login_required
def delete_appointment(appointment_id):
    """
    Delete confirmation and handler for appointments.

    Why: Removing obsolete or cancelled appointments must be confirmed.
    How: GET shows confirmation page; POST performs deletion from DB.
    """
    conn = get_db_connection()
    try:
        appointment = conn.execute('SELECT * FROM appointments WHERE id = ?', (appointment_id,)).fetchone()
    finally:
        conn.close()

    if appointment is None:
        flash('Appointment not found.', 'danger')
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        # User confirmed deletion: delete from DB
        conn = get_db_connection()
        try:
            conn.execute('DELETE FROM appointments WHERE id = ?', (appointment_id,))
            conn.commit()
        finally:
            conn.close()

        flash('Appointment deleted successfully.', 'success')
        return redirect(url_for('dashboard'))

    # GET: show confirmation template
    return render_template('delete_confirm.html', appointment=appointment)


if __name__ == '__main__':
    # Run the Flask development server
    app.run(debug=True)
