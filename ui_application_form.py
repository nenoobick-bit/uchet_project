"""
Application form UI module.
Dialog for adding and editing contest/grant applications.
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QTextEdit, QComboBox,
    QDateEdit, QFormLayout, QMessageBox, QFrame
)
from PyQt6.QtCore import Qt, QDate, pyqtSignal
from PyQt6.QtGui import QFont


class ApplicationForm(QDialog):
    """Dialog for creating and editing applications."""
    application_saved = pyqtSignal()

    def __init__(self, app_manager, user_data, application=None):
        super().__init__()
        self.app_manager = app_manager
        self.user_data = user_data
        self.application = application
        self.init_ui()

    def init_ui(self):
        """Initialize the application form dialog."""
        self.setWindowTitle("Добавить заявку" if not self.application else "Редактировать заявку")
        self.setFixedSize(520, 600)
        self.setModal(True)

        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(18)
        main_layout.setContentsMargins(30, 28, 30, 28)

        # Title
        title = QLabel("Добавить заявку" if not self.application else "Редактировать заявку")
        title.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        title.setStyleSheet("color: #111827;")
        main_layout.addWidget(title)

        # Form container
        form_container = QFrame()
        form_container.setStyleSheet("""
            QFrame {
                background-color: #f9fafb;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
                padding: 18px;
            }
        """)
        form_layout = QFormLayout(form_container)
        form_layout.setSpacing(14)
        form_layout.setContentsMargins(18, 18, 18, 18)
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        # Contest name
        self.contest_name = QLineEdit()
        self.contest_name.setPlaceholderText("Введите название конкурса или гранта")
        self.contest_name.setFixedHeight(42)
        self.contest_name.setFont(QFont("Segoe UI", 13))
        form_layout.addRow("Название:", self.contest_name)

        # Organizer
        self.organizer = QLineEdit()
        self.organizer.setPlaceholderText("Введите название организации")
        self.organizer.setFixedHeight(42)
        self.organizer.setFont(QFont("Segoe UI", 13))
        form_layout.addRow("Организатор:", self.organizer)

        # Date
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("dd.MM.yyyy")
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setFixedHeight(42)
        self.date_edit.setFont(QFont("Segoe UI", 13))
        form_layout.addRow("Дата:", self.date_edit)

        # Status
        self.status_combo = QComboBox()
        self.status_combo.addItems(["Новая", "Рассмотрена", "Отклонена", "Принята"])
        self.status_combo.setFixedHeight(42)
        self.status_combo.setFont(QFont("Segoe UI", 13))
        form_layout.addRow("Статус:", self.status_combo)

        # Comment
        self.comment = QTextEdit()
        self.comment.setPlaceholderText("Дополнительные комментарии...")
        self.comment.setMaximumHeight(100)
        self.comment.setFont(QFont("Segoe UI", 13))
        form_layout.addRow("Комментарий:", self.comment)

        main_layout.addWidget(form_container)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(12)

        self.cancel_btn = QPushButton("Отмена")
        self.cancel_btn.setFixedHeight(44)
        self.cancel_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Medium))
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: white;
                color: #374151;
                border: 2px solid #d1d5db;
                border-radius: 6px;
                padding: 0 22px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #f3f4f6;
                border-color: #9ca3af;
            }
        """)
        self.cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_btn)

        self.save_btn = QPushButton("Сохранить")
        self.save_btn.setFixedHeight(44)
        self.save_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Medium))
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: white;
                border: 2px solid #3b82f6;
                border-radius: 6px;
                padding: 0 22px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #2563eb;
                border-color: #2563eb;
            }
        """)
        self.save_btn.clicked.connect(self.handle_save)
        button_layout.addWidget(self.save_btn)

        main_layout.addLayout(button_layout)

        # Load existing data if editing
        if self.application:
            self.load_application_data()

        # Apply global stylesheet
        self.setStyleSheet("""
            QLineEdit, QComboBox, QDateEdit {
                padding: 8px 12px;
                border: 1px solid #d1d5db;
                border-radius: 6px;
                font-size: 14px;
                background-color: white;
            }
            QLineEdit:focus, QComboBox:focus, QDateEdit:focus {
                border: 2px solid #3b82f6;
            }
            QTextEdit {
                border: 1px solid #d1d5db;
                border-radius: 6px;
                font-size: 14px;
                padding: 8px;
                background-color: white;
            }
            QTextEdit:focus {
                border: 2px solid #3b82f6;
            }
            QFormLayout > QLabel {
                font-size: 14px;
                color: #374151;
                font-weight: 600;
                min-width: 100px;
            }
        """)

    def load_application_data(self):
        """Load existing application data into form fields."""
        self.contest_name.setText(self.application["contest_name"])
        self.organizer.setText(self.application["organizer"])

        # Parse date string (YYYY-MM-DD)
        date_str = self.application["date"]
        try:
            year, month, day = map(int, date_str.split("-"))
            self.date_edit.setDate(QDate(year, month, day))
        except Exception:
            pass

        # Set status
        status = self.application["status"]
        index = self.status_combo.findText(status)
        if index >= 0:
            self.status_combo.setCurrentIndex(index)

        # Set comment
        if self.application["comment"]:
            self.comment.setPlainText(self.application["comment"])

    def handle_save(self):
        """Handle form submission."""
        contest_name = self.contest_name.text().strip()
        organizer = self.organizer.text().strip()
        date = self.date_edit.date().toString("yyyy-MM-dd")
        status = self.status_combo.currentText()
        comment = self.comment.toPlainText().strip()

        if not contest_name or not organizer:
            QMessageBox.warning(self, "Ошибка", "Заполните название конкурса и организатора")
            return

        if self.application:
            # Update existing application
            success, message = self.app_manager.update_application(
                self.application["id"], contest_name, organizer, date, status, comment,
                user_id=self.user_data["id"]
            )
        else:
            # Create new application
            success, message = self.app_manager.create_application(
                self.user_data["id"], contest_name, organizer, date, status, comment
            )

        if success:
            QMessageBox.information(self, "Успех", message)
            self.application_saved.emit()
            self.accept()
        else:
            QMessageBox.warning(self, "Ошибка", message)
