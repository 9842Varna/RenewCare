
import pyodbc

connection_string = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost\\SQLEXPRESS;"
    "DATABASE=FirstChoice;"
    "UID=sa;"
    "PWD=sa123;"
)

try:
    connection = pyodbc.connect(connection_string)
    print("FirstChoice Database Connected Successfully!")

    connection.close()

except Exception as error:
    print("Database Connection Failed:", error)
