"""
Applications module.
Handles CRUD operations for contest/grant applications.
All users can view all applications.
Edit/delete permissions are enforced by role in the UI layer.
"""

from database import Database

# Available application statuses
STATUSES = ["Новая", "Рассмотрена", "Отклонена", "Принята"]


class ApplicationManager:
    """Manages application records."""

    def __init__(self, db: Database):
        """Initialize with database connection."""
        self.db = db

    def create_application(self, user_id, contest_name, organizer, date, status="Новая", comment=""):
        """
        Create a new application.
        Returns: (success: bool, message: str)
        """
        if not contest_name or not organizer or not date:
            return False, "Название конкурса, организатор и дата обязательны"

        app_id = self.db.create_application(user_id, contest_name, organizer, date, status, comment)

        # Log creation in history
        if app_id:
            self.db.log_application_change(
                app_id, user_id, "create",
                details=f"Заявка создана: {contest_name}"
            )

        return True, "Заявка добавлена успешно"

    def update_application(self, app_id, contest_name, organizer, date, status, comment, user_id=None):
        """
        Update an existing application.
        Returns: (success: bool, message: str)
        """
        if not contest_name or not organizer or not date:
            return False, "Название конкурса, организатор и дата обязательны"

        self.db.update_application(app_id, contest_name, organizer, date, status, comment, user_id)

        return True, "Заявка обновлена успешно"

    def delete_application(self, app_id, user_id=None):
        """Delete an application."""
        # Log deletion before removing
        if user_id:
            app = self.db.get_application_by_id(app_id)
            if app:
                self.db.log_application_change(
                    app_id, user_id, "delete",
                    details=f"Заявка удалена: {app['contest_name']}"
                )

        self.db.delete_application(app_id)
        return True, "Заявка удалена успешно"

    def get_all_applications(self):
        """Get all applications (visible to all users)."""
        return self.db.get_all_applications()

    def get_applications_sorted(self, sort_by="date", sort_order="DESC"):
        """Get all applications with custom sorting."""
        return self.db.get_applications_sorted(sort_by, sort_order)

    def get_applications_filtered(self, status=None, sort_by="date", sort_order="DESC"):
        """Get applications filtered by status with sorting."""
        return self.db.get_applications_filtered(status, sort_by, sort_order)

    def search_applications(self, search_term):
        """Search applications by contest name or organizer."""
        return self.db.search_applications(search_term)

    def get_application(self, app_id):
        """Get a single application by ID."""
        return self.db.get_application_by_id(app_id)

    def get_application_history(self, app_id):
        """Get change history for an application."""
        return self.db.get_application_history(app_id)

    def get_recent_notifications(self, limit=10):
        """Get recent application changes for notifications."""
        return self.db.get_recent_notifications(limit)
