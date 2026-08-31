import oracledb

# connect to Oracle XE
connection = oracledb.connect(
    user="c##TEST",
    password="test123",
    host="localhost",
    port=1521,
    service_name="xe"
)

print("Connected Successfully!")

cursor = connection.cursor()




cursor.execute("""
CREATE TABLE customers(
    customer_id NUMBER PRIMARY KEY,
    customer_name VARCHAR2(30),
    phone_number VARCHAR2(15) unique
)
""")

cursor.execute("""
CREATE TABLE expenses(
    expense_id NUMBER PRIMARY KEY,
    customer_id NUMBER,
    category VARCHAR2(20),
    amount NUMBER,

    FOREIGN KEY (customer_id)
    REFERENCES customers(customer_id)
)
""")



connection.commit()


cursor.close()
connection.close()

print("Connection Closed")