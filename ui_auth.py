"""
Authentication UI module.
Login and registration forms with role selection.
"""
import sys
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QStackedWidget, QMessageBox, QFrame, QComboBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPixmap
import os

from auth import ROLE_VIEWER


def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller."""
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)


class AuthPage(QWidget):
    """Authentication page with login and registration forms."""
    login_successful = pyqtSignal(dict)

    def __init__(self, auth_manager):
        super().__init__()
        self.auth_manager = auth_manager
        self.init_ui()

    def init_ui(self):
        """Initialize the authentication page UI."""
        main_layout = QHBoxLayout(self)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Left panel with logo
        left_panel = self.create_left_panel()
        main_layout.addWidget(left_panel)

        # Right panel with forms
        right_panel = self.create_right_panel()
        main_layout.addWidget(right_panel)

        # Apply stylesheet
        self.setStyleSheet("""
            QWidget {
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QLabel {
                color: #333333;
            }
            QLineEdit, QComboBox {
                padding: 12px 14px;
                border: 2px solid #d1d5db;
                border-radius: 6px;
                font-size: 15px;
                background-color: white;
                min-height: 46px;
            }
            QLineEdit:focus, QComboBox:focus {
                border: 2px solid #3b82f6;
            }
            QPushButton {
                padding: 12px 24px;
                border-radius: 6px;
                font-size: 15px;
                font-weight: 600;
                min-height: 48px;
                color: #111827;
            }
            QPushButton#primary {
                background-color: #3b82f6;
                color: white;
                border: 2px solid #3b82f6;
            }
            QPushButton#primary:hover {
                background-color: #2563eb;
                border-color: #2563eb;
                color: white;
            }
            QPushButton#primary:pressed {
                background-color: #1d4ed8;
                border-color: #1d4ed8;
                color: white;
            }
            QPushButton#secondary {
                background-color: white;
                color: #3b82f6;
                border: 2px solid #3b82f6;
            }
            QPushButton#secondary:hover {
                background-color: #eff6ff;
                color: #1d4ed8;
                border-color: #2563eb;
            }
            QPushButton#secondary:pressed {
                background-color: #dbeafe;
                color: #1d4ed8;
                border-color: #1d4ed8;
            }
            QLabel#form_label {
                font-size: 14px;
                font-weight: 600;
                color: #374151;
                min-height: 24px;
            }
        """)

    def create_left_panel(self):
        """Create left panel with large logo and branding."""
        panel = QFrame()
        panel.setFixedWidth(340)
        panel.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1e3a5f, stop:1 #2563eb);
            }
        """)

        layout = QVBoxLayout(panel)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(20)

        # Large logo - using resource_path for PyInstaller compatibility
        logo_path = resource_path("logo.png")
        if os.path.exists(logo_path):
            logo_label = QLabel()
            pixmap = QPixmap(logo_path)
            scaled_pixmap = pixmap.scaled(160, 160, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(scaled_pixmap)
            logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(logo_label)

        # App title
        title = QLabel("Учет заявок")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")
        layout.addWidget(title)

        # Subtitle
        subtitle = QLabel("Конкурсы и гранты")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setFont(QFont("Segoe UI", 14))
        subtitle.setStyleSheet("color: rgba(255, 255, 255, 0.8);")
        layout.addWidget(subtitle)

        layout.addStretch()

        return panel

    def create_right_panel(self):
        """Create right panel with stacked login/register forms."""
        panel = QFrame()
        panel.setStyleSheet("background-color: #f8f9fa;")

        layout = QVBoxLayout(panel)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)

        # Stacked widget for forms
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet("background-color: #f8f9fa;")

        self.login_form = self.create_login_form()
        self.register_form = self.create_register_form()

        self.stacked_widget.addWidget(self.login_form)
        self.stacked_widget.addWidget(self.register_form)

        layout.addWidget(self.stacked_widget)

        return panel

    def create_login_form(self):
        """Create login form widget."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(50, 60, 50, 60)
        layout.setSpacing(18)

        # Title
        title = QLabel("Вход в систему")
        title.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        title.setStyleSheet("color: #111827;")
        layout.addWidget(title)

        layout.addSpacing(20)

        # Username
        username_label = QLabel("Имя пользователя")
        username_label.setObjectName("form_label")
        layout.addWidget(username_label)

        self.login_username = QLineEdit()
        self.login_username.setPlaceholderText("Введите логин")
        layout.addWidget(self.login_username)

        # Password
        password_label = QLabel("Пароль")
        password_label.setObjectName("form_label")
        layout.addWidget(password_label)

        self.login_password = QLineEdit()
        self.login_password.setPlaceholderText("Введите пароль")
        self.login_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.login_password.returnPressed.connect(self.handle_login)
        layout.addWidget(self.login_password)

        layout.addSpacing(10)

        # Login button
        self.login_btn = QPushButton("Войти")
        self.login_btn.setObjectName("primary")
        self.login_btn.clicked.connect(self.handle_login)
        layout.addWidget(self.login_btn)

        # Register link
        register_link = QPushButton("Нет аккаунта? Зарегистрироваться")
        register_link.setObjectName("secondary")
        register_link.clicked.connect(lambda: self.stacked_widget.setCurrentWidget(self.register_form))
        layout.addWidget(register_link)

        layout.addStretch()

        return widget

    def create_register_form(self):
        """Create registration form widget with role selection."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(50, 60, 50, 60)
        layout.setSpacing(18)

        # Title
        title = QLabel("Регистрация")
        title.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        title.setStyleSheet("color: #111827;")
        layout.addWidget(title)

        layout.addSpacing(20)

        # Username
        username_label = QLabel("Имя пользователя")
        username_label.setObjectName("form_label")
        layout.addWidget(username_label)

        self.reg_username = QLineEdit()
        self.reg_username.setPlaceholderText("Придумайте логин")
        layout.addWidget(self.reg_username)

        # Password
        password_label = QLabel("Пароль")
        password_label.setObjectName("form_label")
        layout.addWidget(password_label)

        self.reg_password = QLineEdit()
        self.reg_password.setPlaceholderText("Придумайте пароль (мин. 6 символов)")
        self.reg_password.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.reg_password)

        # Confirm password
        confirm_label = QLabel("Подтвердите пароль")
        confirm_label.setObjectName("form_label")
        layout.addWidget(confirm_label)

        self.reg_confirm_password = QLineEdit()
        self.reg_confirm_password.setPlaceholderText("Повторите пароль")
        self.reg_confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.reg_confirm_password.returnPressed.connect(self.handle_register)
        layout.addWidget(self.reg_confirm_password)

        layout.addSpacing(10)

        # Register button
        self.register_btn = QPushButton("Зарегистрироваться")
        self.register_btn.setObjectName("primary")
        self.register_btn.clicked.connect(self.handle_register)
        layout.addWidget(self.register_btn)

        # Login link
        login_link = QPushButton("Уже есть аккаунт? Войти")
        login_link.setObjectName("secondary")
        login_link.clicked.connect(lambda: self.stacked_widget.setCurrentWidget(self.login_form))
        layout.addWidget(login_link)

        layout.addStretch()

        return widget

    def handle_login(self):
        """Handle login form submission."""
        username = self.login_username.text().strip()
        password = self.login_password.text()

        if not username or not password:
            QMessageBox.warning(self, "Ошибка входа", "Заполните все поля")
            return

        success, user_data, message = self.auth_manager.authenticate(username, password)

        if success:
            self.login_successful.emit(user_data)
        else:
            QMessageBox.warning(self, "Ошибка входа", message)

    def handle_register(self):
        """Handle registration form submission."""
        username = self.reg_username.text().strip()
        password = self.reg_password.text()
        confirm_password = self.reg_confirm_password.text()

        if password != confirm_password:
            QMessageBox.warning(self, "Ошибка регистрации", "Пароли не совпадают")
            return

        # All new users get viewer role by default
        success, message = self.auth_manager.register_user(username, password, ROLE_VIEWER)

        if success:
            QMessageBox.information(
                self,
                "Регистрация успешна",
                "Аккаунт создан. Теперь вы можете войти."
            )
            self.stacked_widget.setCurrentWidget(self.login_form)
            self.reg_username.clear()
            self.reg_password.clear()
            self.reg_confirm_password.clear()
        else:
            QMessageBox.warning(self, "Ошибка регистрации", message)

    def clear_login_fields(self):
        """Clear login form fields after logout."""
        self.login_username.clear()
        self.login_password.clear()