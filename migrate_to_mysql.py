import sqlite3
from mysql_database import get_connection

SQLITE_DB = "datapulse.db"

def migrate_data():

    print("\n===== DATAPULSE MYSQL MIGRATION =====")

    # Connect to SQLite
    sqlite_conn = sqlite3.connect(SQLITE_DB)
    sqlite_cursor = sqlite_conn.cursor()

    # Connect to MySQL
    mysql_conn = get_connection()

    if mysql_conn is None:
        print("MySQL connection failed.")
        sqlite_conn.close()
        return

    mysql_cursor = mysql_conn.cursor()

    try:
        # 1. Migrate batches
        sqlite_cursor.execute("""
            SELECT batch_id, created_at, total_records,
                   issue_count, status
            FROM batches
        """)

        batches = sqlite_cursor.fetchall()

        for batch in batches:
            mysql_cursor.execute("""
                INSERT IGNORE INTO batches
                (batch_id, created_at, total_records,
                 issue_count, status)
                VALUES (%s, %s, %s, %s, %s)
            """, batch)

        print("Batches migrated:", len(batches))

        # 2. Migrate transactions
        sqlite_cursor.execute("""
            SELECT batch_id, row_number, transaction_id,
                   customer_id, transaction_date,
                   amount, payment_method
            FROM transactions
        """)

        transactions = sqlite_cursor.fetchall()

        for transaction in transactions:
            mysql_cursor.execute("""
                INSERT IGNORE INTO transactions
                (batch_id, `row_number`, transaction_id,
                 customer_id, transaction_date,
                 amount, payment_method)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, transaction)

        print("Transactions migrated:", len(transactions))

        # 3. Migrate quality issues
        sqlite_cursor.execute("""
            SELECT batch_id, issue_number, transaction_id,
                   issue_type, severity, details
            FROM quality_issues
        """)

        issues = sqlite_cursor.fetchall()

        for issue in issues:
            mysql_cursor.execute("""
                INSERT IGNORE INTO quality_issues
                (batch_id, issue_number, transaction_id,
                 issue_type, severity, details)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, issue)

        print("Quality findings migrated:", len(issues))

        # Commit changes
        mysql_conn.commit()

        print("\nMigration completed successfully!")

    except Exception as error:
        mysql_conn.rollback()
        print("Migration failed:", error)

    finally:
        mysql_cursor.close()
        mysql_conn.close()
        sqlite_conn.close()


if __name__ == "__main__":
    migrate_data()
