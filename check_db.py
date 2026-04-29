import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

# Показать таблицы
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
print("Таблицы:", cursor.fetchall())

# Пример: посмотреть пользователей
cursor.execute("SELECT * FROM users;")
print("Данные:", cursor.fetchall())

conn.close()