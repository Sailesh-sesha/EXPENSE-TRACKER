"""
This module contains the exact database logic that used to live inside the
Tkinter screens (expense_insert.py, expense_delete.py, update.py,
expense_summary.py). None of the queries, conditions, or business rules were
changed - only the GUI (Toplevel windows, Entry widgets, messagebox popups)
was stripped out, since that part is now handled by Streamlit widgets in
app.py.
"""

from db import get_connection


def add_or_update_expense(cust_id, category, amount):
    """
    Mirrors add_expense() from expense_insert.py.

    Looks up an existing expense row for this customer/category. If one
    exists, it is updated (respecting the existing limit) - identical to
    the original logic. If none exists, "new_category" is returned so the
    caller (app.py) can ask for an optional limit, exactly like the
    original code opened a second Toplevel window to ask for the limit.

    Returns one of:
        ("updated", message)
        ("limit_reached", message)
        ("new_category", None)
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""SELECT amount,limit_expense
                      FROM expenses
                      WHERE customer_id=:1
                      AND LOWER(category)=:2""",
                      [cust_id, category])

    result = cursor.fetchone()

    if result:
        current, limit_value = result

        if limit_value is not None and current + amount > limit_value:
            cursor.close()
            connection.close()
            return "limit_reached", "Expense limit exceeded."

        cursor.execute("""UPDATE expenses
                          SET amount=:1
                          WHERE customer_id=:2
                          AND LOWER(category)=:3""",
                       [current + amount, cust_id, category])

        connection.commit()
        cursor.close()
        connection.close()
        return "updated", "Expense Updated Successfully"

    cursor.close()
    connection.close()
    return "new_category", None


def save_new_expense(cust_id, category, amount, date, limit_value):
    """
    Mirrors the save() function that used to live inside the "Expense
    Limit" Toplevel window in expense_insert.py.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO expenses
        VALUES(
            expense_seq.NEXTVAL,
            :1,:2,:3,:4,
            TO_DATE(:5,'DD-MM-YYYY')
        )
    """, [cust_id, category, amount, limit_value, date])

    connection.commit()
    cursor.close()
    connection.close()
    return "Expense Added Successfully"


def delete_expense(cust_id, expense_name):
    """
    Mirrors delete() from expense_delete.py exactly.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""select expense_id from expenses where customer_id = :1 
                       and category = :2 """, [cust_id, expense_name])

    result = cursor.fetchone()

    if result:
        cursor.execute("""delete from expenses where customer_id = :1 
                        and expense_id = :2 """, [cust_id, result[0]])

        connection.commit()
        cursor.close()
        connection.close()
        return True, "Category successfully deleted"
    else:
        cursor.close()
        connection.close()
        return False, "Category Not found"


def update_expense_amount(cust_id, expense_name, amount):
    """
    Mirrors the update() function from update.py exactly.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT expense_id, limit_expense
        FROM expenses
        WHERE customer_id = :1
        AND category = :2
        """,
        [cust_id, expense_name]
    )

    row = cursor.fetchone()

    if row:
        expense_id = row[0]
        limit_value = row[1]

        if limit_value is not None and amount > limit_value:
            cursor.close()
            connection.close()
            return False, "Amount exceeds expense limit."
        else:
            cursor.execute(
                """
                UPDATE expenses
                SET amount = :1
                WHERE expense_id = :2
                """,
                [amount, expense_id]
            )

            connection.commit()
            cursor.close()
            connection.close()
            return True, "Expense Updated Successfully."
    else:
        cursor.close()
        connection.close()
        return False, "Expense not found."


def get_expenses(cust_id):
    """
    Mirrors the SELECT used inside summary() from expense_summary.py exactly.
    Returns the raw rows: (expense_id, customer_id, category, amount,
    limit_expense, date).
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM expenses
        WHERE customer_id = :1
        ORDER BY expense_id
        """,
        [cust_id]
    )

    rows = cursor.fetchall()

    cursor.close()
    connection.close()

    return rows
