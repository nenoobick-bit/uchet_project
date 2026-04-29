# Учет заявок на конкурсы и гранты

Desktop application for tracking contest and grant applications.

## Features

- User authentication with role-based access (admin/user)
- CRUD operations for applications
- Search and filter applications
- Admin user management
- SQLite local database
- Clean, modern UI with PyQt6

## Requirements

- Python 3.11+
- PyQt6
- PyInstaller (for building executable)

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python main.py
```

## Quick start on a new computer (GitHub clone)

1. Install prerequisites:
   - Python 3.11+
   - Git

2. Clone the repository and open the project folder:
```bash
git clone https://github.com/nenoobick-bit/uchet_project.git
cd uchet_project
```

3. Create and activate a virtual environment (recommended):

Windows (cmd):
```bat
python -m venv .venv
.venv\Scripts\activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Run tests (shows a short report with status and description for each test):
```bash
python -m unittest -v
```

6. Run the application:
```bash
python main.py
```

## Building Executable

To build a Windows executable:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name="УчетЗаявок" --add-data "logo.png;." main.py
```

Or use the provided build script:
```bash
build.bat
```

The executable will be in the `dist` folder.

## Default Admin Account

- Username: `admin`
- Password: `admin123`

**Change this password immediately after first login!**

## Project Structure

```
uchet_project/
├── main.py                 # Application entry point
├── database.py             # SQLite database operations
├── auth.py                 # Authentication and user management
├── applications.py         # Application CRUD operations
├── ui_auth.py              # Login/registration UI
├── ui_mainwindow.py        # Main window UI
├── ui_application_form.py  # Application form UI
├── requirements.txt        # Python dependencies
├── logo.png                # Application logo
├── app.spec                # PyInstaller spec file
└── build.bat               # Windows build script
```

## Database

The application uses SQLite with automatic database creation on first run.
Database file: `database.db` (created automatically)

### Tables

- **Users**: id, username, password_hash, role, created_at
- **Applications**: id, user_id, contest_name, organizer, date, status, comment, created_at

## Roles

- **Administrator**: Full access to all applications and user management
- **User**: Can manage own applications only
