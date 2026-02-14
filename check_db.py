import sqlite3

conn = sqlite3.connect('backend/brd_platform.db')
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [row[0] for row in cursor.fetchall()]
print("Tables in database:", tables)

if 'users' in tables:
    cursor.execute("PRAGMA table_info(users)")
    columns = cursor.fetchall()
    print("\nUsers table columns:")
    for col in columns:
        print(f"  - {col[1]} ({col[2]})")
conn.close()
