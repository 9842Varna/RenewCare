import pyodbc
from db_connection import connection_string

connection = pyodbc.connect(connection_string)
cursor = connection.cursor()

for table in ["Equipment", "PlantEquipment"]:
    print(f"\n--- {table} COLUMNS ---")

    cursor.execute("""
        SELECT COLUMN_NAME, DATA_TYPE
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_NAME = ?
        ORDER BY ORDINAL_POSITION
    """, table)

    for row in cursor.fetchall():
        print(f"{row.COLUMN_NAME} - {row.DATA_TYPE}")

connection.close()