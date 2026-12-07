import sqlite3

connection = sqlite3.connect("expenses.db")

cursor = connection.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item TEXT,
    category TEXT,
    amount REAL
)
""")

connection.commit()

print("Database created successfully!")

connection.close()