
import pyodbc
from db_connection import connection_string

connection = pyodbc.connect(connection_string)
cursor = connection.cursor()

query = """
SELECT
    E.EquipmentID,
    E.Specification,
    E.Category,
    PE.PlantID,

    COUNT(SRD.SRSlNo) AS TotalServiceRecords,

    SUM(CASE WHEN SRD.ServiceStatus = 'P'
        THEN 1 ELSE 0 END) AS PendingCount,

    SUM(CASE WHEN SRD.ServiceStatus = 'A'
        THEN 1 ELSE 0 END) AS AssignedCount,

    SUM(CASE WHEN SRD.ServiceStatus = 'O'
        THEN 1 ELSE 0 END) AS OpenCount,

    SUM(CASE WHEN SRD.ServiceStatus = 'C'
        THEN 1 ELSE 0 END) AS CompletedCount

FROM dbo.Equipment E

INNER JOIN dbo.PlantEquipment PE
    ON E.EquipmentID = PE.EquipmentID

LEFT JOIN dbo.ServiceRequest SR
    ON PE.PlantID = SR.PlantID

LEFT JOIN dbo.ServiceRequestDetail SRD
    ON SR.SRID = SRD.SRID
    AND E.EquipmentID = SRD.Equipment

GROUP BY
    E.EquipmentID,
    E.Specification,
    E.Category,
    PE.PlantID

ORDER BY TotalServiceRecords DESC
"""

cursor.execute(query)

columns = [column[0] for column in cursor.description]

print("\nCORRECTED EQUIPMENT MAINTENANCE ANALYSIS\n")

for row in cursor.fetchall():
    print(dict(zip(columns, row)))

connection.close()
