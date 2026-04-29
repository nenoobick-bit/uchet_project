"""
Authentication module.
Handles user registration, login, and password hashing.
Supports three roles: admin, creator, viewer.
"""

import hashlib
from database import Database

# Role constants
ROLE_ADMIN = "admin"
ROLE_CREATOR = "creator"
ROLE_VIEWER = "viewer"

ROLE_LABELS = {
    ROLE_ADMIN: "Администратор",
    ROLE_CREATOR: "Создатель заявок",
    ROLE_VIEWER: "Обычный пользователь",
}


class AuthManager:
    """Manages user authentication and authorization."""

    def __init__(self, db: Database):
        """Initialize with database connection."""
        self.db = db

    @staticmethod
    def hash_password(password):
        """Hash password using SHA-256."""
        return hashlib.sha256(password.encode()).hexdigest()

    def register_user(self, username, password, role=ROLE_VIEWER):
        """
        Register a new user.
        Returns: (success: bool, message: str)
        """
        if not username or not password:
            return False, "Имя пользователя и пароль обязательны"

        if len(username) < 3:
            return False, "Имя пользователя должно содержать минимум 3 символа"

        if len(password) < 6:
            return False, "Пароль должен содержать минимум 6 символов"

        if role not in ROLE_LABELS:
            return False, "Недопустимая роль"

        password_hash = self.hash_password(password)
        success = self.db.create_user(username, password_hash, role)

        if success:
            return True, "Регистрация успешна"
        else:
            return False, "Имя пользователя уже занято"

    def authenticate(self, username, password):
        """
        Authenticate user credentials.
        Returns: (success: bool, user_data: dict or None, message: str)
        """
        if not username or not password:
            return False, None, "Введите имя пользователя и пароль"

        user = self.db.get_user_by_username(username)

        if not user:
            return False, None, "Пользователь не найден"

        password_hash = self.hash_password(password)

        if user["password_hash"] == password_hash:
            user_data = {
                "id": user["id"],
                "username": user["username"],
                "role": user["role"],
            }
            return True, user_data, "Вход выполнен успешно"
        else:
            return False, None, "Неверный пароль"

    def get_role_label(self, role):
        """Get human-readable role label."""
        return ROLE_LABELS.get(role, role)

    def can_edit_applications(self, user_data):
        """Check if user can edit applications (admin or creator)."""
        return user_data["role"] in (ROLE_ADMIN, ROLE_CREATOR)

    def can_delete_applications(self, user_data):
        """Check if user can delete applications (admin or creator)."""
        return user_data["role"] in (ROLE_ADMIN, ROLE_CREATOR)

    def can_manage_users(self, user_data):
        """Check if user can manage other users (admin only)."""
        return user_data["role"] == ROLE_ADMIN

    def can_edit_any_application(self, user_data):
        """Check if user can edit any application (admin only)."""
        return user_data["role"] == ROLE_ADMIN

    def change_password(self, user_id, new_password):
        """Change user password."""
        if len(new_password) < 6:
            return False, "Пароль должен содержать минимум 6 символов"

        password_hash = self.hash_password(new_password)
        self.db.update_user(user_id, password_hash=password_hash)
        return True, "Пароль изменен успешно"
