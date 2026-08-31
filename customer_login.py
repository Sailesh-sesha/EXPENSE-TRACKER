from db import get_connection

def login_customer(cust_id , cust_name , cust_ph):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""select customer_id from customers where customer_id = :1
                   and customer_name = :2 and phone_number = :3""",
               [cust_id , cust_name , cust_ph])
    

    if(cursor.fetchone()):
        return True
    else:
        return False

    

    