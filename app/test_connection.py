
from db import get_connection

try:
    connection = get_connection()

    print("Successfully connected to Oracle Database!")

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            SYS_CONTEXT('USERENV', 'SESSION_USER'),
            SYS_CONTEXT('USERENV', 'CON_NAME')
        FROM dual
    """)

    result = cursor.fetchone()

    print("Database User:", result[0])
    print("Container:", result[1])

    cursor.close()
    connection.close()

except Exception as error:
    print("Database connection failed!")
    print("Error:", error)
