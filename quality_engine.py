
import pandas as pd


def run_quality_checks(historical, incoming):

    issues = []

    # Check 1: Missing values
    required_columns = [
        "transaction_id",
        "customer_id",
        "transaction_date",
        "amount",
        "payment_method"
    ]

    for column in required_columns:
        missing_rows = incoming[incoming[column].isna()]

        for index, row in missing_rows.iterrows():
            issues.append({
                "transaction_id": row["transaction_id"],
                "issue_type": "Missing Value",
                "severity": "High",
                "details": f"{column} is missing"
            })

    # Check 2: Duplicate transaction IDs
    duplicates = incoming[
        incoming["transaction_id"].duplicated(keep=False)
    ]

    for _, row in duplicates.iterrows():
        issues.append({
            "transaction_id": row["transaction_id"],
            "issue_type": "Duplicate Transaction",
            "severity": "High",
            "details": "Transaction ID appears more than once"
        })

    # Check 3: Invalid transaction amounts
    invalid_amounts = incoming[
        pd.to_numeric(incoming["amount"], errors="coerce") <= 0
    ]

    for _, row in invalid_amounts.iterrows():
        issues.append({
            "transaction_id": row["transaction_id"],
            "issue_type": "Invalid Amount",
            "severity": "High",
            "details": f"Invalid transaction amount: {row['amount']}"
        })

    # Check 4: Unusually high transaction amounts
    historical_amounts = pd.to_numeric(
        historical["amount"], errors="coerce"
    ).dropna()

    incoming_amounts = pd.to_numeric(
        incoming["amount"], errors="coerce"
    )

    if len(historical_amounts) > 1:
        historical_mean = historical_amounts.mean()
        historical_std = historical_amounts.std()

        upper_limit = historical_mean + (3 * historical_std)

        unusual = incoming[
            (incoming_amounts > upper_limit)
            & (incoming_amounts.notna())
        ]

        for _, row in unusual.iterrows():
            issues.append({
                "transaction_id": row["transaction_id"],
                "issue_type": "Amount Anomaly",
                "severity": "Medium",
                "details": (
                    f"Amount {row['amount']} exceeds "
                    f"historical threshold {upper_limit:.2f}"
                )
            })

    # Check 5: Unusually small incoming batch
    if len(historical) > 0:
        expected_minimum = len(historical) * 0.70

        if len(incoming) < expected_minimum:
            issues.append({
                "transaction_id": "BATCH_LEVEL",
                "issue_type": "Low Record Count",
                "severity": "High",
                "details": (
                    f"Incoming batch has {len(incoming)} records. "
                    f"Expected at least {expected_minimum:.0f}"
                )
            })

    # Convert findings into a DataFrame
    issue_columns = [
        "transaction_id",
        "issue_type",
        "severity",
        "details"
    ]

    issues_df = pd.DataFrame(issues, columns=issue_columns)

    return issues_df
