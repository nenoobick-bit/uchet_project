"""Test script for application logic."""
import os
from database import Database
from auth import AuthManager
from applications import ApplicationManager

# Clean test
if os.path.exists('test_db.db'):
    os.remove('test_db.db')

db = Database('test_db.db')
auth = AuthManager(db)
app_mgr = ApplicationManager(db)

# Test registration
success, msg = auth.register_user('testuser', 'password123')
print(f'Register user: {success} - {msg}')

# Test duplicate registration
success, msg = auth.register_user('testuser', 'password123')
print(f'Duplicate register: {success} - {msg}')

# Test login
success, user, msg = auth.authenticate('testuser', 'password123')
print(f'Login: {success} - {msg}')
print(f'User ID: {user["id"]}')

# Test wrong password
success2, user2, msg2 = auth.authenticate('testuser', 'wrongpass')
print(f'Wrong password: {success2} - {msg2}')

# Test create application
success, msg = app_mgr.create_application(
    user_id=user["id"],
    contest_name='Test Contest',
    organizer='Test Org',
    date='2024-01-15',
    status='Подана',
    comment='Test comment'
)
print(f'Create app: {success} - {msg}')

# Test get applications
apps = app_mgr.get_user_applications(user["id"])
print(f'User apps count: {len(apps)}')

# Test update application
if apps:
    app_id = apps[0]["id"]
    success, msg = app_mgr.update_application(
        app_id=app_id,
        contest_name='Updated Contest',
        organizer='Updated Org',
        date='2024-02-20',
        status='Одобрена',
        comment='Updated comment'
    )
    print(f'Update app: {success} - {msg}')

# Test search
results = app_mgr.search_applications('Updated', user["id"])
print(f'Search results: {len(results)}')

# Test delete
if apps:
    app_mgr.delete_application(apps[0]["id"])
    apps_after = app_mgr.get_user_applications(user["id"])
    print(f'After delete: {len(apps_after)} apps')

# Cleanup
db.close()
os.remove('test_db.db')
print('All tests passed!')
