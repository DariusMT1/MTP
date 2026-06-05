# Family Doctor Appointment Management System

Project for the Programming Technologies course. A small, beginner-friendly web application that allows a family doctor to manage patient appointments.

## Technologies Used
- Python 3
- Flask (micro web framework)
- SQLite (lightweight file-based database)
- XML for authentication
- HTML5, CSS3, Jinja2 templates for frontend

## Project Structure

FamilyDoctorSystem/

- `app.py` - Main Flask application with routes, authentication, and database access.
- `init_db.py` - Script to initialize the SQLite database and create the `appointments` table.
- `database.db` - SQLite database file (created/initialized by `init_db.py`).
- `doctor.xml` - XML file containing doctor credentials used for login.
- `requirements.txt` - Python dependencies (Flask).
- `templates/` - Jinja2 HTML templates for the app UI.
- `static/style.css` - Custom CSS for the UI.

## Database Description

Table: `appointments`

Columns:
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `patient_name` TEXT NOT NULL
- `phone` TEXT NOT NULL
- `health_card` TEXT NOT NULL
- `appointment_date` TEXT NOT NULL
- `appointment_time` TEXT NOT NULL
- `reason` TEXT

## Application Features

- Authentication using `doctor.xml` (username/password)
- View all appointments on a dashboard
- Search appointments by patient name or phone number
- Add new appointments with validation
- Edit existing appointments with validation
- Delete appointments with confirmation
- Logout to destroy session

## Installation Steps

1. Create a virtual environment:

```bash (in codespace github pe sistem macOS)
python -m venv venv
source venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Initialize the database:

```bash
python init_db.py
```

4. Run the application:

```bash
python app.py
```

The app will be available at `http://127.0.0.1:5000/`.

## How Authentication Works

- Credentials are stored in `doctor.xml` as plain text for teaching purposes.
- On login, the application parses `doctor.xml`, reads the `username` and `password` elements, and compares them to the submitted form values.
- If they match, a Flask session key `user` is set and the doctor is redirected to the dashboard. If not, an error is shown.

## How SQLite Is Used

- The app uses SQLite via Python's built-in `sqlite3` module.
- `init_db.py` creates the `appointments` table if it does not exist.
- `app.py` opens connections with a helper function, uses parameterized queries to avoid SQL injection, and closes connections after operations.

## University Requirements Mapping

1. Authentication form: Implemented in `templates/login.html` and `app.py` using `doctor.xml`.
2. Display records from database: `dashboard` route and `templates/dashboard.html` show appointments.
3. Search functionality: Search box on dashboard filters by patient name or phone (`q` parameter).
4. Delete functionality: `delete_confirm` template and `delete` route provide confirmation and deletion.
5. Validation of all editable fields: `validate_appointment_form` in `app.py` checks all required fields and phone rules.

## Notes for the Oral Examination

- All database queries are in `app.py`. Each operation uses prepared statements and a centralized `get_db_connection()` helper.
- Authentication reads `doctor.xml` using Python's `xml.etree.ElementTree`.
- Validation logic is in `validate_appointment_form()` and returns clear user-friendly errors shown in templates.
