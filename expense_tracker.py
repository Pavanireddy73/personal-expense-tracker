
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

while True:

    print("\n===== PERSONAL EXPENSE TRACKER =====")
    print("1. Add Expense")
    print("2. View Expenses")
    print("3. View Category Totals")
    print("4. View Total Spending")
    print("5. Delete Expense")
    print("6. Update Expense")
    print("7. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":

        item = input("Enter expense name: ")
        category = input("Enter category: ")
        amount = float(input("Enter amount: "))

        cursor.execute(
            "INSERT INTO expenses (item, category, amount) VALUES (?, ?, ?)",
            (item, category, amount)
        )

        connection.commit()
        print("Expense added successfully!")

    elif choice == "2":

        cursor.execute("SELECT * FROM expenses")
        records = cursor.fetchall()

        print("\n===== ALL EXPENSES =====")

        for expense in records:
            print("ID:", expense[0], "|", expense[1],
                  "|", expense[2], "| ₹", expense[3])

    elif choice == "3":

        cursor.execute("""
        SELECT category, SUM(amount)
        FROM expenses
        GROUP BY category
        """)

        for record in cursor.fetchall():
            print(record[0], ": ₹", record[1])

    elif choice == "4":

        cursor.execute("SELECT SUM(amount) FROM expenses")
        total = cursor.fetchone()[0]

        print("Total spending: ₹", total if total else 0)

    elif choice == "5":

        expense_id = int(input("Enter expense ID to delete: "))

        cursor.execute(
            "DELETE FROM expenses WHERE id = ?",
            (expense_id,)
        )

        connection.commit()

        if cursor.rowcount > 0:
            print("Expense deleted successfully!")
        else:
            print("Expense ID not found.")

    elif choice == "6":

        expense_id = int(input("Enter expense ID to update: "))

        item = input("Enter new expense name: ")
        category = input("Enter new category: ")
        amount = float(input("Enter new amount: "))

        cursor.execute("""
        UPDATE expenses
        SET item = ?, category = ?, amount = ?
        WHERE id = ?
        """, (item, category, amount, expense_id))

        connection.commit()

        if cursor.rowcount > 0:
            print("Expense updated successfully!")
        else:
            print("Expense ID not found.")

    elif choice == "7":

        print("Thank you for using Expense Tracker!")
        break

    else:
        print("Invalid choice!")

connection.close()
