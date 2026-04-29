"""
Main window UI module.
Main application interface with sidebar navigation and content area.
Uses QStackedWidget for page switching.

Roles:
- admin: full access to all applications and user management
- creator: can add, edit, delete own applications; view all applications
- viewer: read-only access to all applications
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem, QPushButton, QLineEdit,
    QLabel, QFrame, QHeaderView, QMessageBox, QStackedWidget,
    QComboBox, QDialog, QTextEdit, QFormLayout
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPixmap
import os

from ui_application_form import ApplicationForm
from auth import ROLE_ADMIN, ROLE_CREATOR, ROLE_VIEWER, ROLE_LABELS
from applications import STATUSES


class HistoryDialog(QDialog):
    """Dialog showing change history for an application."""

    def __init__(self, history_entries):
        super().__init__()
        self.history_entries = history_entries
        self.init_ui()

    def init_ui(self):
        """Initialize history dialog UI."""
        self.setWindowTitle("История изменений")
        self.setFixedSize(600, 400)
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("История изменений заявки")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: #111827;")
        layout.addWidget(title)

        # History text area
        history_text = QTextEdit()
        history_text.setReadOnly(True)
        history_text.setFont(QFont("Consolas", 11))

        if not self.history_entries:
            history_text.setPlainText("Нет записей об изменениях.")
        else:
            lines = []
            for entry in self.history_entries:
                timestamp = entry["timestamp"]
                username = entry["username"]
                action = entry["action"]
                details = entry["details"]
                lines.append(f"[{timestamp}] {username}: {details}")

            history_text.setPlainText("\n".join(lines))

        layout.addWidget(history_text)

        # Close button
        close_btn = QPushButton("Закрыть")
        close_btn.setFixedHeight(40)
        close_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Medium))
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: white;
                border: 2px solid #3b82f6;
                border-radius: 5px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #2563eb;
                border-color: #2563eb;
            }
        """)
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)


class NotificationsDialog(QDialog):
    """Dialog showing recent notifications."""

    def __init__(self, notifications):
        super().__init__()
        self.notifications = notifications
        self.init_ui()

    def init_ui(self):
        """Initialize notifications dialog UI."""
        self.setWindowTitle("Уведомления")
        self.setFixedSize(600, 400)
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("Последние изменения")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: #111827;")
        layout.addWidget(title)

        # Notifications text area
        notif_text = QTextEdit()
        notif_text.setReadOnly(True)
        notif_text.setFont(QFont("Consolas", 11))

        if not self.notifications:
            notif_text.setPlainText("Нет уведомлений.")
        else:
            lines = []
            for entry in self.notifications:
                timestamp = entry["timestamp"]
                username = entry["username"]
                contest = entry["contest_name"]
                action = entry["action"]
                details = entry["details"]
                lines.append(f"[{timestamp}] {username} ({action}): {contest} - {details}")

            notif_text.setPlainText("\n".join(lines))

        layout.addWidget(notif_text)

        # Close button
        close_btn = QPushButton("Закрыть")
        close_btn.setFixedHeight(40)
        close_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Medium))
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: white;
                border: 2px solid #3b82f6;
                border-radius: 5px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #2563eb;
                border-color: #2563eb;
            }
        """)
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)


class MainWindow(QMainWindow):
    """Main application window with role-based access control."""
    logout = pyqtSignal()

    def __init__(self, db, auth_manager, app_manager, user_data):
        super().__init__()
        self.db = db
        self.auth_manager = auth_manager
        self.app_manager = app_manager
        self.user_data = user_data
        self.is_admin = user_data["role"] == ROLE_ADMIN
        self.is_creator = user_data["role"] == ROLE_CREATOR
        self.is_viewer = user_data["role"] == ROLE_VIEWER

        # Current filter and sort state
        self.current_status_filter = None
        self.current_sort_by = "date"
        self.current_sort_order = "DESC"

        self.init_ui()

    def init_ui(self):
        """Initialize the main window UI."""
        self.setWindowTitle("Учет заявок на конкурсы и гранты")
        self.setMinimumSize(1200, 750)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main horizontal layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Sidebar
        self.sidebar = self.create_sidebar()
        main_layout.addWidget(self.sidebar)

        # Content area with stacked widget
        self.content_stack = QStackedWidget()
        self.content_stack.setStyleSheet("background-color: #f3f4f6;")

        # Pages
        self.applications_page = self.create_applications_page()
        self.content_stack.addWidget(self.applications_page)

        if self.is_admin:
            self.users_page = self.create_users_page()
            self.content_stack.addWidget(self.users_page)

        main_layout.addWidget(self.content_stack)

        # Load initial data
        self.load_applications()

    def create_sidebar(self):
        """Create sidebar navigation menu."""
        sidebar = QFrame()
        sidebar.setFixedWidth(260)
        sidebar.setStyleSheet("""
            QFrame {
                background-color: #1f2937;
                border-right: 1px solid #374151;
            }
        """)

        layout = QVBoxLayout(sidebar)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)

        # Logo section - larger logo in top-left
        logo_section = QFrame()
        logo_section.setStyleSheet("background-color: #111827;")
        logo_section.setFixedHeight(130)
        logo_layout = QVBoxLayout(logo_section)
        logo_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_layout.setSpacing(8)

        logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo.png")
        if os.path.exists(logo_path):
            logo_label = QLabel()
            pixmap = QPixmap(logo_path)
            scaled_pixmap = pixmap.scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(scaled_pixmap)
            logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            logo_layout.addWidget(logo_label)

        app_name = QLabel("Учет заявок")
        app_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        app_name.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        app_name.setStyleSheet("color: #f9fafb;")
        logo_layout.addWidget(app_name)

        layout.addWidget(logo_section)

        # User info
        user_info = QFrame()
        user_info.setStyleSheet("background-color: #374151; padding: 14px;")
        user_info_layout = QVBoxLayout(user_info)
        user_info_layout.setSpacing(4)

        username_label = QLabel(f"  {self.user_data['username']}")
        username_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        username_label.setStyleSheet("color: #f9fafb;")
        user_info_layout.addWidget(username_label)

        role_label_text = ROLE_LABELS.get(self.user_data["role"], self.user_data["role"])
        role_label = QLabel(f"  {role_label_text}")
        role_label.setFont(QFont("Segoe UI", 10))
        role_label.setStyleSheet("color: #9ca3af;")
        user_info_layout.addWidget(role_label)

        layout.addWidget(user_info)

        # Navigation buttons
        nav_frame = QFrame()
        nav_frame.setStyleSheet("background-color: #1f2937;")
        nav_layout = QVBoxLayout(nav_frame)
        nav_layout.setSpacing(6)
        nav_layout.setContentsMargins(14, 20, 14, 20)

        self.nav_applications = QPushButton("  Заявки")
        self.nav_applications.setObjectName("nav_active")
        self.nav_applications.setFixedHeight(46)
        self.nav_applications.setFont(QFont("Segoe UI", 13, QFont.Weight.Medium))
        self.nav_applications.clicked.connect(lambda: self.switch_page(0))
        nav_layout.addWidget(self.nav_applications)

        if self.is_admin:
            self.nav_users = QPushButton("  Пользователи")
            self.nav_users.setFixedHeight(46)
            self.nav_users.setFont(QFont("Segoe UI", 13, QFont.Weight.Medium))
            self.nav_users.clicked.connect(lambda: self.switch_page(1))
            nav_layout.addWidget(self.nav_users)

        nav_layout.addStretch()

        # Notifications button (admin and creator)
        if not self.is_viewer:
            self.nav_notifications = QPushButton("  Уведомления")
            self.nav_notifications.setFixedHeight(46)
            self.nav_notifications.setFont(QFont("Segoe UI", 13, QFont.Weight.Medium))
            self.nav_notifications.clicked.connect(self.show_notifications)
            nav_layout.addWidget(self.nav_notifications)

        # Logout button
        self.logout_btn = QPushButton("  Выйти")
        self.logout_btn.setFixedHeight(46)
        self.logout_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Medium))
        self.logout_btn.clicked.connect(self.handle_logout)
        nav_layout.addWidget(self.logout_btn)

        layout.addWidget(nav_frame)

        # Sidebar button styles
        sidebar.setStyleSheet(sidebar.styleSheet() + """
            QPushButton {
                background-color: transparent;
                color: #d1d5db;
                border: none;
                border-radius: 8px;
                padding: 10px 16px;
                text-align: left;
                font-size: 14px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #374151;
                color: #f9fafb;
            }
            QPushButton#nav_active {
                background-color: #3b82f6;
                color: white;
            }
            QPushButton#nav_active:hover {
                background-color: #2563eb;
            }
        """)

        return sidebar

    def create_applications_page(self):
        """Create applications list page."""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(16)
        layout.setContentsMargins(28, 28, 28, 28)

        # Header
        header = QHBoxLayout()

        title = QLabel("Заявки")
        title.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        title.setStyleSheet("color: #111827;")
        header.addWidget(title)

        header.addStretch()

        # Search box
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Поиск по названию или организатору...")
        self.search_box.setFixedWidth(300)
        self.search_box.setFixedHeight(42)
        self.search_box.setFont(QFont("Segoe UI", 13))
        self.search_box.textChanged.connect(self.search_applications)
        header.addWidget(self.search_box)

        # Add button - only for admin and creator
        self.add_btn = QPushButton("Добавить заявку")
        self.add_btn.setFixedHeight(42)
        self.add_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Medium))
        self.add_btn.setStyleSheet(self._button_style("#3b82f6", "#2563eb"))
        self.add_btn.clicked.connect(self.open_add_form)
        header.addWidget(self.add_btn)

        # Hide add button for viewers
        if self.is_viewer:
            self.add_btn.setVisible(False)

        layout.addLayout(header)

        # Filter and sort controls
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(12)

        # Status filter
        controls_layout.addWidget(QLabel("Статус:"))
        self.status_filter = QComboBox()
        self.status_filter.addItem("Все статусы")
        self.status_filter.addItems(STATUSES)
        self.status_filter.setFixedHeight(38)
        self.status_filter.setFont(QFont("Segoe UI", 12))
        self.status_filter.currentTextChanged.connect(self.apply_filters)
        controls_layout.addWidget(self.status_filter)

        # Sort by
        controls_layout.addWidget(QLabel("Сортировка:"))
        self.sort_combo = QComboBox()
        self.sort_combo.addItem("По дате", "date")
        self.sort_combo.addItem("По названию", "name")
        self.sort_combo.addItem("По статусу", "status")
        self.sort_combo.setFixedHeight(38)
        self.sort_combo.setFont(QFont("Segoe UI", 12))
        self.sort_combo.currentIndexChanged.connect(self.apply_filters)
        controls_layout.addWidget(self.sort_combo)

        # Sort order
        self.sort_order_combo = QComboBox()
        self.sort_order_combo.addItem("По убыванию", "DESC")
        self.sort_order_combo.addItem("По возрастанию", "ASC")
        self.sort_order_combo.setFixedHeight(38)
        self.sort_order_combo.setFont(QFont("Segoe UI", 12))
        self.sort_order_combo.currentIndexChanged.connect(self.apply_filters)
        controls_layout.addWidget(self.sort_order_combo)

        controls_layout.addStretch()
        layout.addLayout(controls_layout)

        # Table
        # Admin sees: ID, Название, Организатор, Дата, Статус, Комментарий, Пользователь
        # Non-admins don't see the ID column
        if self.is_admin:
            self.table = QTableWidget()
            self.table.setColumnCount(7)
            self.table.setHorizontalHeaderLabels([
                "ID", "Название", "Организатор", "Дата", "Статус", "Комментарий", "Пользователь"
            ])
        else:
            self.table = QTableWidget()
            self.table.setColumnCount(6)
            self.table.setHorizontalHeaderLabels([
                "Название", "Организатор", "Дата", "Статус", "Комментарий", "Пользователь"
            ])

        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(40)
        self.table.setFont(QFont("Segoe UI", 12))
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
                gridline-color: #f3f4f6;
            }
            QTableWidget::item {
                padding: 8px 12px;
            }
            QHeaderView::section {
                background-color: #f9fafb;
                color: #374151;
                padding: 12px;
                border: none;
                border-bottom: 2px solid #e5e7eb;
                font-weight: 600;
                font-size: 13px;
            }
        """)
        layout.addWidget(self.table)

        # Action buttons - only for admin and creator
        action_layout = QHBoxLayout()
        action_layout.setSpacing(12)

        self.edit_btn = QPushButton("Редактировать")
        self.edit_btn.setFixedHeight(42)
        self.edit_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Medium))
        self.edit_btn.setStyleSheet(self._button_style("#f59e0b", "#d97706"))
        self.edit_btn.clicked.connect(self.open_edit_form)
        action_layout.addWidget(self.edit_btn)

        self.delete_btn = QPushButton("Удалить")
        self.delete_btn.setFixedHeight(42)
        self.delete_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Medium))
        self.delete_btn.setStyleSheet(self._button_style("#ef4444", "#dc2626"))
        self.delete_btn.clicked.connect(self.delete_application)
        action_layout.addWidget(self.delete_btn)

        self.history_btn = QPushButton("История")
        self.history_btn.setFixedHeight(42)
        self.history_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Medium))
        self.history_btn.setStyleSheet(self._button_style("#6366f1", "#4f46e5"))
        self.history_btn.clicked.connect(self.show_history)
        action_layout.addWidget(self.history_btn)

        action_layout.addStretch()
        layout.addLayout(action_layout)

        # Hide action buttons for viewers
        if self.is_viewer:
            self.edit_btn.setVisible(False)
            self.delete_btn.setVisible(False)

        # Disable buttons initially
        self.edit_btn.setEnabled(False)
        self.delete_btn.setEnabled(False)
        self.history_btn.setEnabled(False)

        # Enable/disable buttons on selection
        self.table.selectionModel().selectionChanged.connect(self.on_selection_changed)

        return page

    def create_users_page(self):
        """Create users management page (admin only)."""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(16)
        layout.setContentsMargins(28, 28, 28, 28)

        # Header
        header = QHBoxLayout()

        title = QLabel("Управление пользователями")
        title.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        title.setStyleSheet("color: #111827;")
        header.addWidget(title)

        header.addStretch()
        layout.addLayout(header)

        # Users table
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(4)
        self.users_table.setHorizontalHeaderLabels(["ID", "Имя пользователя", "Роль", "Действия"])
        self.users_table.setAlternatingRowColors(True)
        self.users_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.users_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.users_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.users_table.verticalHeader().setVisible(False)
        self.users_table.verticalHeader().setDefaultSectionSize(44)
        self.users_table.setFont(QFont("Segoe UI", 12))
        self.users_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
                gridline-color: #f3f4f6;
            }
            QTableWidget::item {
                padding: 8px 12px;
            }
            QHeaderView::section {
                background-color: #f9fafb;
                color: #374151;
                padding: 12px;
                border: none;
                border-bottom: 2px solid #e5e7eb;
                font-weight: 600;
                font-size: 13px;
            }
        """)
        layout.addWidget(self.users_table)

        # Load users
        self.load_users()

        return page

    @staticmethod
    def _button_style(bg_color, hover_color):
        """Generate consistent button stylesheet."""
        return f"""
            QPushButton {{
                background-color: {bg_color};
                color: white;
                border: 2px solid {bg_color};
                border-radius: 5px;
                padding: 0 22px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {hover_color};
                border-color: {hover_color};
            }}
            QPushButton:disabled {{
                background-color: #d1d5db;
                color: #9ca3af;
                border-color: #d1d5db;
            }}
        """

    def switch_page(self, index):
        """Switch between content pages."""
        self.content_stack.setCurrentIndex(index)

        # Update navigation button styles
        if hasattr(self, 'nav_applications'):
            self.nav_applications.setObjectName("nav_active" if index == 0 else "")
            self.nav_applications.style().unpolish(self.nav_applications)
            self.nav_applications.style().polish(self.nav_applications)

        if hasattr(self, 'nav_users'):
            self.nav_users.setObjectName("nav_active" if index == 1 else "")
            self.nav_users.style().unpolish(self.nav_users)
            self.nav_users.style().polish(self.nav_users)

    def apply_filters(self):
        """Apply status filter and sorting to applications table."""
        status_text = self.status_filter.currentText()
        status = None if status_text == "Все статусы" else status_text

        sort_by = self.sort_combo.currentData()
        sort_order = self.sort_order_combo.currentData()

        applications = self.app_manager.get_applications_filtered(status, sort_by, sort_order)

        self.table.setRowCount(len(applications))

        for row, app in enumerate(applications):
            if self.is_admin:
                self.table.setItem(row, 0, QTableWidgetItem(str(app["id"])))
                self.table.setItem(row, 1, QTableWidgetItem(app["contest_name"]))
                self.table.setItem(row, 2, QTableWidgetItem(app["organizer"]))
                self.table.setItem(row, 3, QTableWidgetItem(app["date"]))
                self.table.setItem(row, 4, QTableWidgetItem(app["status"]))
                self.table.setItem(row, 5, QTableWidgetItem(app["comment"] if app["comment"] else ""))
                self.table.setItem(row, 6, QTableWidgetItem(app["username"]))
            else:
                self.table.setItem(row, 0, QTableWidgetItem(app["contest_name"]))
                self.table.setItem(row, 1, QTableWidgetItem(app["organizer"]))
                self.table.setItem(row, 2, QTableWidgetItem(app["date"]))
                self.table.setItem(row, 3, QTableWidgetItem(app["status"]))
                self.table.setItem(row, 4, QTableWidgetItem(app["comment"] if app["comment"] else ""))
                self.table.setItem(row, 5, QTableWidgetItem(app["username"]))

        # Color-code status column
        self._color_status_column()

    def load_applications(self):
        """Load all applications into the table."""
        applications = self.app_manager.get_all_applications()

        self.table.setRowCount(len(applications))

        for row, app in enumerate(applications):
            if self.is_admin:
                self.table.setItem(row, 0, QTableWidgetItem(str(app["id"])))
                self.table.setItem(row, 1, QTableWidgetItem(app["contest_name"]))
                self.table.setItem(row, 2, QTableWidgetItem(app["organizer"]))
                self.table.setItem(row, 3, QTableWidgetItem(app["date"]))
                self.table.setItem(row, 4, QTableWidgetItem(app["status"]))
                self.table.setItem(row, 5, QTableWidgetItem(app["comment"] if app["comment"] else ""))
                self.table.setItem(row, 6, QTableWidgetItem(app["username"]))
            else:
                self.table.setItem(row, 0, QTableWidgetItem(app["contest_name"]))
                self.table.setItem(row, 1, QTableWidgetItem(app["organizer"]))
                self.table.setItem(row, 2, QTableWidgetItem(app["date"]))
                self.table.setItem(row, 3, QTableWidgetItem(app["status"]))
                self.table.setItem(row, 4, QTableWidgetItem(app["comment"] if app["comment"] else ""))
                self.table.setItem(row, 5, QTableWidgetItem(app["username"]))

        # Color-code status column
        self._color_status_column()

    def _color_status_column(self):
        """Apply color coding to status column based on status value."""
        status_col = 4 if self.is_admin else 3
        for row in range(self.table.rowCount()):
            status_item = self.table.item(row, status_col)
            if status_item:
                status = status_item.text()
                if status == "Принята":
                    status_item.setBackground(Qt.GlobalColor.green)
                    status_item.setForeground(Qt.GlobalColor.white)
                elif status == "Отклонена":
                    status_item.setBackground(Qt.GlobalColor.red)
                    status_item.setForeground(Qt.GlobalColor.white)
                elif status == "Рассмотрена":
                    status_item.setBackground(Qt.GlobalColor.yellow)
                elif status == "Новая":
                    status_item.setBackground(Qt.GlobalColor.cyan)

    def load_users(self):
        """Load users into the table (admin only)."""
        if not self.is_admin:
            return

        users = self.db.get_all_users()
        self.users_table.setRowCount(len(users))

        for row, user in enumerate(users):
            self.users_table.setItem(row, 0, QTableWidgetItem(str(user["id"])))
            self.users_table.setItem(row, 1, QTableWidgetItem(user["username"]))
            role_text = ROLE_LABELS.get(user["role"], user["role"])
            self.users_table.setItem(row, 2, QTableWidgetItem(role_text))

            # Role change combo box
            role_combo = QComboBox()
            role_combo.addItems(list(ROLE_LABELS.values()))
            role_combo.setCurrentText(role_text)
            role_combo.setFont(QFont("Segoe UI", 11))
            role_combo.currentTextChanged.connect(
                lambda text, uid=user["id"]: self.change_user_role(uid, text)
            )
            self.users_table.setCellWidget(row, 3, role_combo)

    def change_user_role(self, user_id, role_text):
        """Change user role (admin only)."""
        role_key = ROLE_VIEWER
        for key, label in ROLE_LABELS.items():
            if label == role_text:
                role_key = key
                break

        self.db.update_user(user_id, role=role_key)
        QMessageBox.information(self, "Успех", f"Роль пользователя изменена на '{role_text}'")

    def search_applications(self):
        """Search applications based on search box text."""
        search_term = self.search_box.text().strip()

        if not search_term:
            self.apply_filters()
            return

        applications = self.app_manager.search_applications(search_term)

        self.table.setRowCount(len(applications))

        for row, app in enumerate(applications):
            if self.is_admin:
                self.table.setItem(row, 0, QTableWidgetItem(str(app["id"])))
                self.table.setItem(row, 1, QTableWidgetItem(app["contest_name"]))
                self.table.setItem(row, 2, QTableWidgetItem(app["organizer"]))
                self.table.setItem(row, 3, QTableWidgetItem(app["date"]))
                self.table.setItem(row, 4, QTableWidgetItem(app["status"]))
                self.table.setItem(row, 5, QTableWidgetItem(app["comment"] if app["comment"] else ""))
                self.table.setItem(row, 6, QTableWidgetItem(app["username"]))
            else:
                self.table.setItem(row, 0, QTableWidgetItem(app["contest_name"]))
                self.table.setItem(row, 1, QTableWidgetItem(app["organizer"]))
                self.table.setItem(row, 2, QTableWidgetItem(app["date"]))
                self.table.setItem(row, 3, QTableWidgetItem(app["status"]))
                self.table.setItem(row, 4, QTableWidgetItem(app["comment"] if app["comment"] else ""))
                self.table.setItem(row, 5, QTableWidgetItem(app["username"]))

        self._color_status_column()

    def on_selection_changed(self):
        """Handle table selection changes."""
        selected = self.table.selectionModel().selectedRows()
        has_selection = len(selected) > 0
        self.edit_btn.setEnabled(has_selection)
        self.delete_btn.setEnabled(has_selection)
        self.history_btn.setEnabled(has_selection)

    def _get_app_id_from_row(self, row):
        """Get application ID from table row, handling different column layouts."""
        if self.is_admin:
            return int(self.table.item(row, 0).text())
        else:
            # For non-admins, ID is not in the table. Find by matching data.
            contest_name = self.table.item(row, 0).text()
            organizer = self.table.item(row, 1).text()
            date = self.table.item(row, 2).text()
            applications = self.app_manager.get_all_applications()
            for app in applications:
                if (app["contest_name"] == contest_name and
                        app["organizer"] == organizer and
                        app["date"] == date):
                    return app["id"]
            return None

    def open_add_form(self):
        """Open form to add a new application."""
        if self.is_viewer:
            return

        form = ApplicationForm(self.app_manager, self.user_data)
        form.application_saved.connect(self.load_applications)
        form.exec()

    def open_edit_form(self):
        """Open form to edit selected application."""
        if self.is_viewer:
            return

        selected = self.table.selectionModel().selectedRows()
        if not selected:
            return

        row = selected[0].row()
        app_id = self._get_app_id_from_row(row)

        if app_id:
            application = self.app_manager.get_application(app_id)
            if application:
                form = ApplicationForm(self.app_manager, self.user_data, application)
                form.application_saved.connect(self.load_applications)
                form.exec()

    def delete_application(self):
        """Delete selected application."""
        if self.is_viewer:
            return

        selected = self.table.selectionModel().selectedRows()
        if not selected:
            return

        row = selected[0].row()
        app_id = self._get_app_id_from_row(row)

        if not app_id:
            QMessageBox.warning(self, "Ошибка", "Не удалось определить заявку для удаления")
            return

        reply = QMessageBox.question(
            self,
            "Подтверждение удаления",
            "Вы уверены, что хотите удалить эту заявку?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.app_manager.delete_application(app_id, self.user_data["id"])
            self.load_applications()
            QMessageBox.information(self, "Успех", "Заявка удалена успешно")

    def show_history(self):
        """Show change history for selected application."""
        selected = self.table.selectionModel().selectedRows()
        if not selected:
            return

        row = selected[0].row()
        app_id = self._get_app_id_from_row(row)

        if app_id:
            history = self.app_manager.get_application_history(app_id)
            dialog = HistoryDialog(history)
            dialog.exec()

    def show_notifications(self):
        """Show recent notifications."""
        notifications = self.app_manager.get_recent_notifications()
        dialog = NotificationsDialog(notifications)
        dialog.exec()

    def handle_logout(self):
        """Handle logout action."""
        reply = QMessageBox.question(
            self,
            "Выход из системы",
            "Вы уверены, что хотите выйти?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.logout.emit()
