import oracledb

def get_connection():

    return oracledb.connect(
        user="c##TEST",
        password="test1234",
        host="localhost",
        port=1521,
        service_name="xe"
    )