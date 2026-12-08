
import pyodbc

from db_connection import connection_string

try:
    connection = pyodbc.connect(connection_string)
    cursor = connection.cursor()

    tables = [
        "Plant",
        "Equipment",
        "ServiceRequest",
        "ServiceRequestDetail"
    ]

    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM dbo.[{table}]")
        count = cursor.fetchone()[0]

        print(f"{table}: {count} records")

    connection.close()

except Exception as error:
    print("Data Analysis Error:", error)
