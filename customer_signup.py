from db import get_connection

def signup_customer(customer_name, customer_phone_number):

    connection = get_connection()
    cursor = connection.cursor()

    cust_id = cursor.var(int)

    cursor.execute("""
        SELECT phone_number
        FROM customers
        WHERE phone_number = :1
    """, [customer_phone_number])

    row = cursor.fetchone()
   

    if row:
        cursor.close()
        connection.close()
        return False

    cursor.execute("""
        INSERT INTO customers
        VALUES (
            customer_seq.NEXTVAL,
            :1,
            :2
        )
        RETURNING customer_id INTO :3
    """, [customer_name, customer_phone_number, cust_id])

    connection.commit()
    cursor.close()
    connection.close()

    return cust_id.getvalue()[0]