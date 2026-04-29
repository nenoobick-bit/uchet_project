"""
Database module for SQLite operations.
Handles connection, table creation, and CRUD operations.
Supports three roles: admin, creator, viewer.
Includes change history log for applications.
"""

import sqlite3
from datetime import datetime


class Database:
    """Manages SQLite database connection and operations."""

    def __init__(self, db_path="database.db"):
        """Initialize database connection and create tables if needed."""
        self.db_path = db_path
        self.conn = None
        self.connect()
        self.create_tables()

    def connect(self):
        """Establish connection to SQLite database."""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")

    def create_tables(self):
        """Create database tables if they don't exist."""
        cursor = self.conn.cursor()

        # Create Users table
        # Roles: admin (full access), creator (own applications CRUD), viewer (read-only)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'viewer',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Create Applications table
        # Statuses: Новая, Рассмотрена, Отклонена, Принята
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                contest_name TEXT NOT NULL,
                organizer TEXT NOT NULL,
                date TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Новая',
                comment TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE
            )
        """)

        # Create ApplicationHistory table for change tracking
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ApplicationHistory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                application_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                action TEXT NOT NULL,
                old_status TEXT,
                new_status TEXT,
                details TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (application_id) REFERENCES Applications(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE
            )
        """)

        self.conn.commit()

    def execute_query(self, query, params=None):
        """Execute a database query and return results."""
        cursor = self.conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        return cursor

    def commit(self):
        """Commit pending transactions."""
        self.conn.commit()

    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()

    # User operations
    def create_user(self, username, password_hash, role="viewer"):
        """Create a new user account."""
        try:
            self.execute_query(
                "INSERT INTO Users (username, password_hash, role) VALUES (?, ?, ?)",
                (username, password_hash, role)
            )
            self.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def get_user_by_username(self, username):
        """Retrieve user by username."""
        result = self.execute_query(
            "SELECT * FROM Users WHERE username = ?",
            (username,)
        )
        return result.fetchone()

    def get_user_by_id(self, user_id):
        """Retrieve user by ID."""
        result = self.execute_query(
            "SELECT * FROM Users WHERE id = ?",
            (user_id,)
        )
        return result.fetchone()

    def get_all_users(self):
        """Retrieve all users."""
        result = self.execute_query("SELECT * FROM Users ORDER BY username")
        return result.fetchall()

    def update_user(self, user_id, username=None, password_hash=None, role=None):
        """Update user information."""
        if username and password_hash and role:
            self.execute_query(
                "UPDATE Users SET username = ?, password_hash = ?, role = ? WHERE id = ?",
                (username, password_hash, role, user_id)
            )
        elif password_hash:
            self.execute_query(
                "UPDATE Users SET password_hash = ? WHERE id = ?",
                (password_hash, user_id)
            )
        elif role:
            self.execute_query(
                "UPDATE Users SET role = ? WHERE id = ?",
                (role, user_id)
            )
        self.commit()

    def delete_user(self, user_id):
        """Delete a user account."""
        self.execute_query("DELETE FROM Users WHERE id = ?", (user_id,))
        self.commit()

    # Application operations
    def create_application(self, user_id, contest_name, organizer, date, status="Новая", comment=""):
        """Create a new application. Returns the new application ID."""
        cursor = self.execute_query(
            """INSERT INTO Applications (user_id, contest_name, organizer, date, status, comment)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, contest_name, organizer, date, status, comment)
        )
        self.commit()
        return cursor.lastrowid

    def get_application_by_id(self, app_id):
        """Retrieve application by ID."""
        result = self.execute_query(
            "SELECT * FROM Applications WHERE id = ?",
            (app_id,)
        )
        return result.fetchone()

    def get_all_applications(self):
        """Retrieve all applications with username."""
        result = self.execute_query(
            """SELECT a.*, u.username
               FROM Applications a
               JOIN Users u ON a.user_id = u.id
               ORDER BY a.date DESC"""
        )
        return result.fetchall()

    def get_applications_sorted(self, sort_by="date", sort_order="DESC"):
        """Retrieve all applications with custom sorting."""
        valid_columns = {"date": "a.date", "name": "a.contest_name", "status": "a.status"}
        column = valid_columns.get(sort_by, "a.date")
        order = "DESC" if sort_order == "DESC" else "ASC"

        result = self.execute_query(
            f"""SELECT a.*, u.username
               FROM Applications a
               JOIN Users u ON a.user_id = u.id
               ORDER BY {column} {order}"""
        )
        return result.fetchall()

    def get_applications_filtered(self, status=None, sort_by="date", sort_order="DESC"):
        """Retrieve applications filtered by status with sorting."""
        valid_columns = {"date": "a.date", "name": "a.contest_name", "status": "a.status"}
        column = valid_columns.get(sort_by, "a.date")
        order = "DESC" if sort_order == "DESC" else "ASC"

        if status:
            result = self.execute_query(
                f"""SELECT a.*, u.username
                   FROM Applications a
                   JOIN Users u ON a.user_id = u.id
                   WHERE a.status = ?
                   ORDER BY {column} {order}""",
                (status,)
            )
        else:
            result = self.execute_query(
                f"""SELECT a.*, u.username
                   FROM Applications a
                   JOIN Users u ON a.user_id = u.id
                   ORDER BY {column} {order}"""
            )
        return result.fetchall()

    def update_application(self, app_id, contest_name, organizer, date, status, comment, user_id=None):
        """Update application information and log the change."""
        # Get old status for history
        old_app = self.get_application_by_id(app_id)
        old_status = old_app["status"] if old_app else None

        self.execute_query(
            """UPDATE Applications
               SET contest_name = ?, organizer = ?, date = ?, status = ?, comment = ?
               WHERE id = ?""",
            (contest_name, organizer, date, status, comment, app_id)
        )
        self.commit()

        # Log the change with user_id
        if user_id:
            if old_status and old_status != status:
                self.log_application_change(
                    app_id, user_id, "edit", old_status, status,
                    f"Статус изменен: {old_status} -> {status}"
                )
            else:
                self.log_application_change(
                    app_id, user_id, "edit",
                    details=f"Заявка отредактирована: {contest_name}"
                )

    def delete_application(self, app_id):
        """Delete an application."""
        self.execute_query("DELETE FROM Applications WHERE id = ?", (app_id,))
        self.commit()

    def search_applications(self, search_term):
        """Search all applications by contest name or organizer."""
        result = self.execute_query(
            """SELECT a.*, u.username
               FROM Applications a
               JOIN Users u ON a.user_id = u.id
               WHERE a.contest_name LIKE ? OR a.organizer LIKE ?
               ORDER BY a.date DESC""",
            (f"%{search_term}%", f"%{search_term}%")
        )
        return result.fetchall()

    # Application history operations
    def log_application_change(self, app_id, user_id, action, old_status=None, new_status=None, details=""):
        """Log an application change to history."""
        self.execute_query(
            """INSERT INTO ApplicationHistory (application_id, user_id, action, old_status, new_status, details)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (app_id, user_id, action, old_status, new_status, details)
        )
        self.commit()

    def get_application_history(self, app_id):
        """Get change history for a specific application."""
        result = self.execute_query(
            """SELECT h.*, u.username
               FROM ApplicationHistory h
               JOIN Users u ON h.user_id = u.id
               WHERE h.application_id = ?
               ORDER BY h.timestamp DESC""",
            (app_id,)
        )
        return result.fetchall()

    def get_recent_notifications(self, limit=10):
        """Get recent application changes for notifications."""
        result = self.execute_query(
            """SELECT h.*, u.username,
                  COALESCE(a.contest_name, 'Удаленная заявка') as contest_name
               FROM ApplicationHistory h
               JOIN Users u ON h.user_id = u.id
               LEFT JOIN Applications a ON h.application_id = a.id
               ORDER BY h.timestamp DESC
               LIMIT ?""",
            (limit,)
        )
        return result.fetchall()
