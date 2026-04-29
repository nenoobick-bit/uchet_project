"""Unit tests for authentication and registration flows."""

import os
import tempfile
import unittest

from auth import AuthManager, ROLE_ADMIN, ROLE_VIEWER
from database import Database


class TestAuthManager(unittest.TestCase):
    """Basic positive and negative tests for AuthManager."""

    def setUp(self):
        db_file = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.db_path = db_file.name
        db_file.close()
        self.db = Database(self.db_path)
        self.auth = AuthManager(self.db)

    def tearDown(self):
        self.db.close()
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    # Positive tests (5)
    def test_register_user_success_with_default_role(self):
        """Позитивный: регистрация нового пользователя с ролью viewer по умолчанию."""
        success, message = self.auth.register_user("ivan_user", "pass1234")
        self.assertTrue(success)
        self.assertEqual(message, "Регистрация успешна")

        user = self.db.get_user_by_username("ivan_user")
        self.assertIsNotNone(user)
        self.assertEqual(user["role"], ROLE_VIEWER)

    def test_register_user_success_with_admin_role(self):
        """Позитивный: регистрация пользователя с явно указанной ролью admin."""
        success, message = self.auth.register_user("admin_user", "admin123", ROLE_ADMIN)
        self.assertTrue(success)
        self.assertEqual(message, "Регистрация успешна")

    def test_authenticate_success(self):
        """Позитивный: успешный вход по корректным логину и паролю."""
        self.auth.register_user("petr_user", "mypassword")
        success, user_data, message = self.auth.authenticate("petr_user", "mypassword")

        self.assertTrue(success)
        self.assertEqual(message, "Вход выполнен успешно")
        self.assertIsNotNone(user_data)
        self.assertEqual(user_data["username"], "petr_user")

    def test_hash_password_returns_sha256_hex(self):
        """Позитивный: хэш пароля стабилен и имеет SHA-256 длину (64 символа)."""
        digest = self.auth.hash_password("secret123")
        self.assertEqual(len(digest), 64)
        self.assertEqual(digest, self.auth.hash_password("secret123"))

    def test_change_password_success_and_reauth(self):
        """Позитивный: после смены пароля вход с новым паролем успешен."""
        self.auth.register_user("olga_user", "oldpass123")
        success, user_data, _ = self.auth.authenticate("olga_user", "oldpass123")
        self.assertTrue(success)

        changed, message = self.auth.change_password(user_data["id"], "newpass123")
        self.assertTrue(changed)
        self.assertEqual(message, "Пароль изменен успешно")

        success_new, _, _ = self.auth.authenticate("olga_user", "newpass123")
        self.assertTrue(success_new)

    # Negative tests (5)
    def test_register_fails_with_empty_username(self):
        """Негативный: регистрация отклоняется при пустом имени пользователя."""
        success, message = self.auth.register_user("", "pass1234")
        self.assertFalse(success)
        self.assertEqual(message, "Имя пользователя и пароль обязательны")

    def test_register_fails_with_short_username(self):
        """Негативный: регистрация отклоняется при слишком коротком логине."""
        success, message = self.auth.register_user("ab", "pass1234")
        self.assertFalse(success)
        self.assertEqual(message, "Имя пользователя должно содержать минимум 3 символа")

    def test_register_fails_with_short_password(self):
        """Негативный: регистрация отклоняется при слишком коротком пароле."""
        success, message = self.auth.register_user("validname", "12345")
        self.assertFalse(success)
        self.assertEqual(message, "Пароль должен содержать минимум 6 символов")

    def test_register_fails_with_duplicate_username(self):
        """Негативный: нельзя зарегистрировать второго пользователя с тем же логином."""
        self.auth.register_user("same_user", "pass1234")
        success, message = self.auth.register_user("same_user", "anotherpass")
        self.assertFalse(success)
        self.assertEqual(message, "Имя пользователя уже занято")

    def test_authenticate_fails_with_wrong_password(self):
        """Негативный: вход отклоняется, если пароль введён неверно."""
        self.auth.register_user("sergey_user", "goodpass")
        success, user_data, message = self.auth.authenticate("sergey_user", "badpass")

        self.assertFalse(success)
        self.assertIsNone(user_data)
        self.assertEqual(message, "Неверный пароль")


if __name__ == "__main__":
    unittest.main()
