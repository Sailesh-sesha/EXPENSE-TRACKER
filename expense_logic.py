

from db import get_connection


def add_or_update_expense(cust_id, category, amount):
   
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
