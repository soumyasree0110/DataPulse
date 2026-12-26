import streamlit as st
import pandas as pd
import hashlib
from pathlib import Path

from mysql_database import get_connection
from quality_engine import run_quality_checks
from database import initialize_database, save_results

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="DataPulse | Quality Monitor",
    page_icon="📊",
    layout="wide"
)

st.title("📊 DataPulse")
st.subheader("Intelligent Data Quality & Anomaly Monitoring")

st.markdown(
    "Monitor incoming datasets, investigate anomalies "
    "and track data quality across processing batches."
)

st.divider()

# --------------------------------------------------
# UPLOAD AND PROCESS NEW BATCH
# --------------------------------------------------

st.subheader("📤 Upload a New Batch")

uploaded_file = st.file_uploader(
    "Choose a transaction CSV file",
    type=["csv"]
)

if uploaded_file is not None:

    try:
        file_bytes = uploaded_file.getvalue()

        incoming = pd.read_csv(
            uploaded_file
        )

        required_columns = [
            "transaction_id",
            "customer_id",
            "transaction_date",
            "amount",
            "payment_method"
        ]

        missing_columns = [
            col for col in required_columns
            if col not in incoming.columns
        ]

        if missing_columns:
            st.error(
                f"Missing required columns: {missing_columns}"
            )

        elif st.button("Process Batch"):

            historical = pd.read_csv(
                Path("data/historical_data.csv")
            )

            batch_hash = hashlib.sha256(
                file_bytes
            ).hexdigest()[:12]

            batch_id = f"BATCH-{batch_hash}"

            issues = run_quality_checks(
                historical,
                incoming
            )

            initialize_database()

            saved = save_results(
                batch_id,
                incoming,
                issues
            )

            if saved:
                

                st.success(
                    f"Batch {batch_id} processed successfully!"
                )

                st.write(
                    f"Records processed: {len(incoming)}"
                )

                st.write(
                    f"Issues detected: {len(issues)}"
                )

                st.rerun()

            else:
                st.warning(
                    "This batch has already been processed."
                )

    except Exception as e:
        st.error(f"Processing failed: {e}")

# --------------------------------------------------
# MYSQL DATABASE FUNCTIONS
# --------------------------------------------------

@st.cache_data(ttl=5)
def load_batches():
    connection = get_connection()

    if connection is None:
        raise RuntimeError("Could not connect to MySQL.")

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT batch_id, created_at, total_records,
                   issue_count, status
            FROM batches
            ORDER BY created_at DESC
        """)

        return pd.DataFrame(cursor.fetchall())

    finally:
        cursor.close()
        connection.close()


def load_batch_data(batch_id):
    connection = get_connection()

    if connection is None:
        raise RuntimeError("Could not connect to MySQL.")

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT transaction_id, issue_type, severity, details
            FROM quality_issues
            WHERE batch_id = %s
            ORDER BY issue_number
        """, (batch_id,))

        issues = pd.DataFrame(
            cursor.fetchall(),
            columns=["transaction_id", "issue_type", "severity", "details"]
        )

        cursor.execute("""
            SELECT transaction_id, customer_id,
                   transaction_date, amount, payment_method
            FROM transactions
            WHERE batch_id = %s
            ORDER BY `row_number`
        """, (batch_id,))

        transactions = pd.DataFrame(
            cursor.fetchall(),
            columns=[
                "transaction_id",
                "customer_id",
                "transaction_date",
                "amount",
                "payment_method"
            ]
        )

        return issues, transactions

    finally:
        cursor.close()
        connection.close()


# --------------------------------------------------
# DATABASE CONNECTION AND BATCH HISTORY
# --------------------------------------------------

try:
    batches = load_batches()

except Exception as e:
    st.error(f"Database connection error: {e}")
    st.stop()

st.subheader("📦 Batch History")

if batches.empty:
    st.info("No processed batches found. Run python main.py.")
    st.stop()

st.dataframe(
    batches,
    use_container_width=True,
    hide_index=True
)

batch_ids = batches["batch_id"].tolist()

selected_batch = st.selectbox(
    "Select a batch to investigate",
    batch_ids
)

try:
    issues, incoming = load_batch_data(selected_batch)

except Exception as e:
    st.error(f"Could not load batch data: {e}")
    st.stop()

batch_info = batches[
    batches["batch_id"] == selected_batch
].iloc[0]

st.caption(f"Currently investigating: {selected_batch}")

st.divider()


# --------------------------------------------------
# METRICS
# --------------------------------------------------

total_records = len(incoming)
total_issues = len(issues)

affected_ids = set(
    issues.loc[
        (issues["transaction_id"] != "BATCH_LEVEL")
        & (issues["transaction_id"].notna()),
        "transaction_id"
    ].astype(str)
)

affected_records = incoming[
    incoming["transaction_id"].astype(str).isin(affected_ids)
].shape[0]

clean_records = total_records - affected_records

clean_rate = (
    clean_records / total_records * 100
    if total_records else 0
)

st.subheader("📌 Data Quality Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Incoming Records", total_records)
c2.metric("Issues Detected", total_issues)
c3.metric("Affected Records", affected_records)
c4.metric("Clean Record Rate", f"{clean_rate:.1f}%")

st.caption(
    "Issue findings count alerts. Affected records count "
    "transaction rows with at least one record-level issue."
)

st.divider()


# --------------------------------------------------
# ANALYTICS
# --------------------------------------------------

st.subheader("📈 Quality Analytics")

left, right = st.columns(2)

with left:
    st.markdown("**Issues by Category**")

    if not issues.empty:
        st.bar_chart(
            issues["issue_type"].value_counts(),
            height=300
        )
    else:
        st.success("No quality issues detected.")

with right:
    st.markdown("**Issues by Severity**")

    if not issues.empty:
        severity_counts = (
            issues["severity"]
            .value_counts()
            .reindex(["High", "Medium", "Low"], fill_value=0)
        )

        st.bar_chart(severity_counts, height=300)
    else:
        st.success("No severity alerts.")

st.divider()


# --------------------------------------------------
# SEVERITY SUMMARY
# --------------------------------------------------

st.subheader("🚨 Investigation Summary")

high = (issues["severity"] == "High").sum()
medium = (issues["severity"] == "Medium").sum()
low = (issues["severity"] == "Low").sum()

c1, c2, c3 = st.columns(3)

c1.metric("High Severity", int(high))
c2.metric("Medium Severity", int(medium))
c3.metric("Low Severity", int(low))

if high > 0:
    st.warning(f"{high} high-severity findings require attention.")

st.divider()


# --------------------------------------------------
# INVESTIGATION REPORT
# --------------------------------------------------

st.subheader("🔍 Detailed Investigation Report")

if issues.empty:
    st.success("This batch passed all quality checks.")

else:
    selected_severity = st.multiselect(
        "Filter by severity",
        ["High", "Medium", "Low"],
        default=["High", "Medium", "Low"]
    )

    filtered_issues = issues[
        issues["severity"].isin(selected_severity)
    ]

    st.dataframe(
        filtered_issues,
        use_container_width=True,
        hide_index=True
    )

    report = filtered_issues.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "⬇️ Download Investigation Report",
        data=report,
        file_name=f"{selected_batch}_report.csv",
        mime="text/csv"
    )

st.divider()


# --------------------------------------------------
# TRANSACTION PREVIEW
# --------------------------------------------------

st.subheader("📂 Transaction Data")

st.caption(f"Showing the first 10 of {total_records} records.")

st.dataframe(
    incoming.head(10),
    use_container_width=True,
    hide_index=True
)

st.divider()


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.caption(
    "DataPulse | Batch-Based Data Quality Monitoring | MySQL"
)




