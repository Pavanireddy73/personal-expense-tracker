
from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import date

app = Flask(__name__)

# Database connection
def get_db_connection():
    connection = sqlite3.connect("expenses.db")
    connection.row_factory = sqlite3.Row
    return connection

# Add date column if it doesn't exist
def update_database():
    connection = get_db_connection()

    columns = [
        row["name"]
        for row in connection.execute(
            "PRAGMA table_info(expenses)"
        ).fetchall()
    ]

    if "expense_date" not in columns:

        connection.execute(
            "ALTER TABLE expenses ADD COLUMN expense_date TEXT"
        )

        connection.execute("""
            UPDATE expenses
            SET expense_date = date('now')
            WHERE expense_date IS NULL
        """)

    connection.commit()
    connection.close()

# Dashboard
@app.route("/", methods=["GET", "POST"])
def home():

    connection = get_db_connection()

    # Add expense
    if request.method == "POST":

        item = request.form["item"]
        category = request.form["category"]
        amount = float(request.form["amount"])
        expense_date = request.form["expense_date"]

        connection.execute("""
            INSERT INTO expenses
            (item, category, amount, expense_date)
            VALUES (?, ?, ?, ?)
        """, (item, category, amount, expense_date))

        connection.commit()
        connection.close()

        return redirect(url_for("home"))

    # Dashboard calculations
    total = connection.execute(
        "SELECT SUM(amount) FROM expenses"
    ).fetchone()[0]

    count = connection.execute(
        "SELECT COUNT(*) FROM expenses"
    ).fetchone()[0]

    categories = connection.execute(
        "SELECT COUNT(DISTINCT category) FROM expenses"
    ).fetchone()[0]

    # Get all expenses
    expenses = connection.execute(
        "SELECT * FROM expenses ORDER BY expense_date DESC, id DESC"
    ).fetchall()

    # Category-wise totals
    category_rows = connection.execute("""
        SELECT category, SUM(amount)
        FROM expenses
        GROUP BY category
    """).fetchall()

    category_data = [
        [row[0], row[1]]
        for row in category_rows
    ]

    connection.close()

    return render_template(
        "index.html",
        total=total or 0,
        count=count,
        categories=categories,
        expenses=expenses,
        category_data=category_data,
        today=date.today().isoformat()
    )

# Delete expense
@app.route("/delete/<int:id>", methods=["POST"])
def delete_expense(id):

    connection = get_db_connection()

    connection.execute(
        "DELETE FROM expenses WHERE id = ?",
        (id,)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("home"))

# Edit expense
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_expense(id):

    connection = get_db_connection()

    if request.method == "POST":

        item = request.form["item"]
        category = request.form["category"]
        amount = float(request.form["amount"])
        expense_date = request.form["expense_date"]

        connection.execute("""
            UPDATE expenses
            SET item = ?, category = ?, amount = ?, expense_date = ?
            WHERE id = ?
        """, (item, category, amount, expense_date, id))

        connection.commit()
        connection.close()

        return redirect(url_for("home"))

    expense = connection.execute(
        "SELECT * FROM expenses WHERE id = ?",
        (id,)
    ).fetchone()

    connection.close()

    if expense is None:
        return "Expense not found", 404

    return render_template(
        "edit.html",
        expense=expense
    )

if __name__ == "__main__":
    update_database()
    app.run(debug=True)