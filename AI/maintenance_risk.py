
import pyodbc
from db_connection import connection_string


# --------------------------------------------------
# 1. DATABASE CONNECTION
# --------------------------------------------------

try:
    connection = pyodbc.connect(connection_string)
    cursor = connection.cursor()

    print("FirstChoice Database Connected Successfully!")


    # --------------------------------------------------
    # 2. EQUIPMENT MAINTENANCE DATA
    # --------------------------------------------------

    query = """
    WITH ServiceStats AS
    (
        SELECT
            SR.PlantID,
            SRD.Equipment AS EquipmentID,

            COUNT(*) AS TotalServices,

            SUM(CASE
                WHEN SRD.ServiceStatus = 'P'
                THEN 1 ELSE 0
            END) AS PendingCount,

            SUM(CASE
                WHEN SRD.ServiceStatus = 'A'
                THEN 1 ELSE 0
            END) AS AssignedCount,

            SUM(CASE
                WHEN SRD.ServiceStatus = 'O'
                THEN 1 ELSE 0
            END) AS OpenCount,

            SUM(CASE
                WHEN SRD.ServiceStatus = 'C'
                THEN 1 ELSE 0
            END) AS CompletedCount

        FROM dbo.ServiceRequest SR

        INNER JOIN dbo.ServiceRequestDetail SRD
            ON SR.SRID = SRD.SRID

        GROUP BY
            SR.PlantID,
            SRD.Equipment
    ),

    IssueCounts AS
    (
        SELECT
            SR.PlantID,
            SRD.Equipment AS EquipmentID,
            SRD.IssueID,
            COUNT(*) AS IssueOccurrences

        FROM dbo.ServiceRequest SR

        INNER JOIN dbo.ServiceRequestDetail SRD
            ON SR.SRID = SRD.SRID

        GROUP BY
            SR.PlantID,
            SRD.Equipment,
            SRD.IssueID

        HAVING COUNT(*) > 1
    ),

    RepeatStats AS
    (
        SELECT
            PlantID,
            EquipmentID,

            SUM(IssueOccurrences - 1)
                AS RepeatIssueCount

        FROM IssueCounts

        GROUP BY
            PlantID,
            EquipmentID
    )

    SELECT
        PE.PlantID,
        E.EquipmentID,
        E.Specification,

        COALESCE(S.TotalServices, 0)
            AS TotalServices,

        COALESCE(S.PendingCount, 0)
            AS PendingCount,

        COALESCE(S.AssignedCount, 0)
            AS AssignedCount,

        COALESCE(S.OpenCount, 0)
            AS OpenCount,

        COALESCE(S.CompletedCount, 0)
            AS CompletedCount,

        COALESCE(R.RepeatIssueCount, 0)
            AS RepeatIssueCount

    FROM dbo.PlantEquipment PE

    INNER JOIN dbo.Equipment E
        ON PE.EquipmentID = E.EquipmentID

    LEFT JOIN ServiceStats S
        ON PE.PlantID = S.PlantID
        AND E.EquipmentID = S.EquipmentID

    LEFT JOIN RepeatStats R
        ON PE.PlantID = R.PlantID
        AND E.EquipmentID = R.EquipmentID

    ORDER BY
        PE.PlantID,
        E.EquipmentID
    """


    cursor.execute(query)

    records = cursor.fetchall()


    # --------------------------------------------------
    # 3. MAINTENANCE ATTENTION SCORE
    # --------------------------------------------------

    print("\nFIRSTCHOICE AI MAINTENANCE ANALYSIS")
    print("=" * 65)

    results = []

    for row in records:

        pending_score = min(
            row.PendingCount * 15, 30
        )

        open_score = min(
            row.OpenCount * 20, 40
        )

        assigned_score = min(
            row.AssignedCount * 5, 10
        )

        repeat_score = min(
            row.RepeatIssueCount * 5, 20
        )


        risk_score = (
            pending_score
            + open_score
            + assigned_score
            + repeat_score
        )


        # --------------------------------------------------
        # 4. ATTENTION LEVEL
        # --------------------------------------------------

        if risk_score >= 60:
            risk_level = "HIGH"

        elif risk_score >= 30:
            risk_level = "MODERATE"

        else:
            risk_level = "LOW"


        # --------------------------------------------------
        # 5. AI RECOMMENDATIONS
        # --------------------------------------------------

        recommendations = []

        if row.PendingCount > 0:
            recommendations.append(
                "Complete pending maintenance"
            )

        if row.OpenCount > 0:
            recommendations.append(
                "Prioritize open service requests"
            )

        if row.AssignedCount > 0:
            recommendations.append(
                "Follow up with assigned technician"
            )

        if row.RepeatIssueCount > 0:
            recommendations.append(
                "Investigate repeated equipment issues"
            )

        if not recommendations:
            recommendations.append(
                "Continue routine maintenance"
            )


        # --------------------------------------------------
        # 6. STORE RESULTS
        # --------------------------------------------------

        result = {
            "PlantID": row.PlantID,
            "EquipmentID": row.EquipmentID,
            "Equipment": row.Specification,

            "TotalServices": row.TotalServices,
            "Pending": row.PendingCount,
            "Assigned": row.AssignedCount,
            "Open": row.OpenCount,
            "Completed": row.CompletedCount,

            "RepeatedIssues": row.RepeatIssueCount,

            "AttentionScore": risk_score,
            "AttentionLevel": risk_level,

            "AIRecommendations": recommendations
        }

        results.append(result)


        # --------------------------------------------------
        # 7. DISPLAY RESULTS
        # --------------------------------------------------

        print("\nPlant ID       :", result["PlantID"])
        print("Equipment ID   :", result["EquipmentID"])
        print("Equipment      :", result["Equipment"])

        print("Total Services :", result["TotalServices"])
        print("Pending        :", result["Pending"])
        print("Assigned       :", result["Assigned"])
        print("Open           :", result["Open"])
        print("Completed      :", result["Completed"])

        print("Repeated Issues:", result["RepeatedIssues"])

        print("Attention Score:", result["AttentionScore"], "/ 100")
        print("Attention Level:", result["AttentionLevel"])

        print("AI Recommendations:")

        for recommendation in recommendations:
            print(" -", recommendation)

        print("-" * 65)


    # --------------------------------------------------
    # 8. HIGHEST ATTENTION EQUIPMENT
    # --------------------------------------------------

    print("\nTOP MAINTENANCE PRIORITIES")
    print("=" * 65)

    top_results = sorted(
        results,
        key=lambda item: item["AttentionScore"],
        reverse=True
    )

    for item in top_results[:5]:

        print(
            f"Plant {item['PlantID']} | "
            f"Equipment {item['EquipmentID']} | "
            f"Score {item['AttentionScore']} | "
            f"{item['AttentionLevel']}"
        )


    print("\nAI MAINTENANCE ANALYSIS COMPLETED!")


except Exception as error:

    print("\nMaintenance Analysis Error:", error)


finally:

    if "connection" in locals():
        connection.close()

        print("\nDatabase Connection Closed.")
