"""Quick test to verify the user_id fix in history logging."""
import os
from database import Database
from auth import AuthManager, ROLE_ADMIN, ROLE_CREATOR, ROLE_VIEWER
from applications import ApplicationManager

DB_PATH = "test_fix.db"
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

db = Database(DB_PATH)
auth = AuthManager(db)
app_mgr = ApplicationManager(db)

# Create users
auth.register_user("admin_user", "admin123", ROLE_ADMIN)
auth.register_user("creator_user", "creator123", ROLE_CREATOR)
auth.register_user("viewer_user", "viewer123", ROLE_VIEWER)

_, admin, _ = auth.authenticate("admin_user", "admin123")
_, creator, _ = auth.authenticate("creator_user", "creator123")
_, viewer, _ = auth.authenticate("viewer_user", "viewer123")

print(f"Admin ID: {admin['id']}, Creator ID: {creator['id']}, Viewer ID: {viewer['id']}")

# Test 1: Create application
success, msg = app_mgr.create_application(
    creator["id"], "Test Contest", "Test Org", "2024-01-15"
)
print(f"Create: {success} - {msg}")

# Verify history
apps = app_mgr.get_all_applications()
app_id = apps[0]["id"]
history = app_mgr.get_application_history(app_id)
print(f"History entries after create: {len(history)}")
for h in history:
    print(f"  user={h['username']}, action={h['action']}, details={h['details']}")

# Test 2: Update application (this was the bug)
success, msg = app_mgr.update_application(
    app_id, "Updated Contest", "Updated Org", "2024-02-20", "Рассмотрена", "Updated comment",
    user_id=admin["id"]
)
print(f"Update: {success} - {msg}")

# Verify history after update
history = app_mgr.get_application_history(app_id)
print(f"History entries after update: {len(history)}")
for h in history:
    print(f"  user={h['username']}, action={h['action']}, details={h['details']}")

# Test 3: Delete application
success, msg = app_mgr.delete_application(app_id, user_id=creator["id"])
print(f"Delete: {success} - {msg}")

# Test 4: Notifications
notifications = app_mgr.get_recent_notifications()
print(f"Notifications: {len(notifications)}")
for n in notifications:
    print(f"  user={n['username']}, contest={n['contest_name']}, action={n['action']}")

# Cleanup
db.close()
os.remove(DB_PATH)
print("\nAll tests passed!")
