"""
Main application entry point.
Handles application startup, window management, and authentication flow.
Uses QStackedWidget for page switching between auth and main windows.
"""

import sys
import os
from PyQt6.QtWidgets import QApplication, QStackedWidget, QMainWindow
from PyQt6.QtGui import QIcon

from database import Database
from auth import AuthManager, ROLE_ADMIN
from applications import ApplicationManager
from ui_auth import AuthPage
from ui_mainwindow import MainWindow


def resource_path(relative_path):
    """Get absolute path to resource (works for dev and PyInstaller)."""
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)


class AppContainer(QMainWindow):
    """Main container that manages auth and main window pages."""

    def __init__(self, db, auth_manager, app_manager):
        super().__init__()
        self.db = db
        self.auth_manager = auth_manager
        self.app_manager = app_manager

        self.setWindowTitle("Учет заявок на конкурсы и гранты")
        self.setMinimumSize(1200, 750)

        # ✅ ВАЖНО: ставим иконку через resource_path и .ico
        self.setWindowIcon(QIcon(resource_path("logo.ico")))

        # Stacked widget for page switching
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # Auth page
        self.auth_page = AuthPage(self.auth_manager)
        self.auth_page.login_successful.connect(self.show_main_page)
        self.stack.addWidget(self.auth_page)

        # Main window placeholder
        self.main_window = None

        # Show auth page by default
        self.stack.setCurrentWidget(self.auth_page)

    def show_main_page(self, user_data):
        """Switch to main application page after successful login."""
        self.main_window = MainWindow(
            self.db, self.auth_manager, self.app_manager, user_data
        )
        self.main_window.logout.connect(self.show_auth_page)
        self.stack.addWidget(self.main_window)
        self.stack.setCurrentWidget(self.main_window)

    def show_auth_page(self):
        """Switch back to authentication page on logout."""
        if self.main_window is not None:
            self.main_window.close()
            self.stack.removeWidget(self.main_window)
            self.main_window = None

        self.auth_page.clear_login_fields()
        self.stack.setCurrentWidget(self.auth_page)


def main():
    """Application entry point."""
    app = QApplication(sys.argv)
    app.setApplicationName("Учет заявок на конкурсы и гранты")

    # ✅ ВАЖНО: иконка для всего приложения
    app.setWindowIcon(QIcon(resource_path("logo.ico")))

    # Initialize database and managers
    db = Database()
    auth_manager = AuthManager(db)
    app_manager = ApplicationManager(db)

    # Create default admin user if no users exist
    users = db.get_all_users()
    if not users:
        auth_manager.register_user("admin", "admin123", ROLE_ADMIN)

    # Create and show main container
    container = AppContainer(db, auth_manager, app_manager)
    container.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()