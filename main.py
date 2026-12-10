
import pandas as pd
import hashlib
from pathlib import Path

from quality_engine import run_quality_checks
from database import (
    initialize_database,
    save_results,
    get_issue_summary,
    get_batch_history
)


def main():

    print("\n===== DATAPULSE =====")
    print("Intelligent Data Quality & Anomaly Monitoring\n")

    historical_path = Path("data/historical_data.csv")
    incoming_path = Path("data/incoming_data.csv")

    historical = pd.read_csv(historical_path)
    incoming = pd.read_csv(incoming_path)

    # Generate a consistent batch ID from file contents
    file_hash = hashlib.sha256(
        incoming_path.read_bytes()
    ).hexdigest()[:12]

    batch_id = f"BATCH-{file_hash}"

    print("Batch ID:", batch_id)
    print("Historical records:", len(historical))
    print("Incoming records:", len(incoming))

    print("\nRunning data quality checks...")

    issues = run_quality_checks(historical, incoming)

    print("\nIssues detected:", len(issues))

    initialize_database()

    saved = save_results(batch_id, incoming, issues)

    if saved:
        print("\nNew batch successfully stored!")
    else:
        print("\nThis batch has already been processed.")
        print("Duplicate database insertion prevented.")

    # Save investigation report
    reports_dir = Path("reports")
    reports_dir.mkdir(exist_ok=True)

    issues.to_csv(
        reports_dir / "investigation_report.csv",
        index=False
    )

    print("\n===== BATCH ISSUE SUMMARY =====")

    summary = get_issue_summary(batch_id)
    print(summary.to_string(index=False))

    print("\n===== BATCH HISTORY =====")

    history = get_batch_history()
    print(history.to_string(index=False))

    print("\nDataPulse pipeline completed!")


if __name__ == "__main__":
    main()

