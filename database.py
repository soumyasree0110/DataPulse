
import pandas as pd
from mysql_database import get_connection


def clean_value(value):
    """Convert pandas and NumPy values into MySQL-compatible values."""

    if pd.isna(value):
        return None

    if hasattr(value, "item"):
        return value.item()

    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()

    return value


def initialize_database():

    connection = get_connection()

    if connection is None:
        raise RuntimeError("Could not connect to MySQL.")

    cursor = connection.cursor()

    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS batches (
                batch_id VARCHAR(50) PRIMARY KEY,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_records INT,
                issue_count INT,
                status VARCHAR(30)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                batch_id VARCHAR(50),
                `row_number` INT,
                transaction_id VARCHAR(100),
                customer_id VARCHAR(100),
                transaction_date VARCHAR(50),
                amount DECIMAL(12,2),
                payment_method VARCHAR(50),
                PRIMARY KEY (batch_id, `row_number`),
                FOREIGN KEY (batch_id)
                REFERENCES batches(batch_id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS quality_issues (
                batch_id VARCHAR(50),
                issue_number INT,
                transaction_id VARCHAR(100),
                issue_type VARCHAR(100),
                severity VARCHAR(30),
                details TEXT,
                PRIMARY KEY (batch_id, issue_number),
                FOREIGN KEY (batch_id)
                REFERENCES batches(batch_id)
            )
        """)

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def save_results(batch_id, incoming, issues):

    connection = get_connection()

    if connection is None:
        raise RuntimeError("Could not connect to MySQL.")

    cursor = connection.cursor()

    try:
        # Check for an existing batch
        cursor.execute("""
            SELECT batch_id
            FROM batches
            WHERE batch_id = %s
        """, (batch_id,))

        existing = cursor.fetchone()

        if existing:
            return False

        # Register the batch
        cursor.execute("""
            INSERT INTO batches
            (batch_id, total_records, issue_count, status)
            VALUES (%s, %s, %s, %s)
        """, (
            batch_id,
            len(incoming),
            len(issues),
            "Processed"
        ))

        # Save incoming transactions
        transaction_data = []

        for row_number, (_, row) in enumerate(
            incoming.iterrows(), start=1
        ):
            transaction_data.append((
                batch_id,
                row_number,
                clean_value(row["transaction_id"]),
                clean_value(row["customer_id"]),
                clean_value(row["transaction_date"]),
                clean_value(row["amount"]),
                clean_value(row["payment_method"])
            ))

        if transaction_data:
            cursor.executemany("""
                INSERT INTO transactions
                (batch_id, `row_number`, transaction_id,
                 customer_id, transaction_date,
                 amount, payment_method)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, transaction_data)

        # Save detected quality issues
        issue_data = []

        for issue_number, (_, row) in enumerate(
            issues.iterrows(), start=1
        ):
            issue_data.append((
                batch_id,
                issue_number,
                clean_value(row["transaction_id"]),
                clean_value(row["issue_type"]),
                clean_value(row["severity"]),
                clean_value(row["details"])
            ))

        if issue_data:
            cursor.executemany("""
                INSERT INTO quality_issues
                (batch_id, issue_number, transaction_id,
                 issue_type, severity, details)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, issue_data)

        connection.commit()

        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def get_batch_history():

    connection = get_connection()

    if connection is None:
        raise RuntimeError("Could not connect to MySQL.")

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT *
            FROM batches
            ORDER BY created_at DESC
        """)

        return pd.DataFrame(cursor.fetchall())

    finally:
        cursor.close()
        connection.close()


def get_issue_summary(batch_id):

    connection = get_connection()

    if connection is None:
        raise RuntimeError("Could not connect to MySQL.")

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT issue_type, COUNT(*) AS total
            FROM quality_issues
            WHERE batch_id = %s
            GROUP BY issue_type
            ORDER BY total DESC
        """, (batch_id,))

        return pd.DataFrame(cursor.fetchall())

    finally:
        cursor.close()
        connection.close()
