from database.db import get_db_connection

try:
    connection = get_db_connection()
    print("SUCCESS! Python connected to MySQL.")
    print("Database:", connection.database)
    connection.close()

except Exception as error:
    print("Connection failed:", error)