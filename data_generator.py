
import pandas as pd
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)


def generate_transactions(count, start_id):
    records = []

    for i in range(count):
        records.append({
            "transaction_id": f"TXN{start_id + i}",
            "customer_id": f"CUST{random.randint(100, 150)}",
            "transaction_date": (
                datetime.today() - timedelta(days=random.randint(1, 30))
            ).strftime("%Y-%m-%d"),
            "amount": round(random.uniform(100, 3000), 2),
            "payment_method": random.choice(
                ["UPI", "Card", "Cash", "NetBanking"]
            )
        })

    return pd.DataFrame(records)


# Generate historical data
historical = generate_transactions(200, 1000)
historical.to_csv(DATA_DIR / "historical_data.csv", index=False)


# Generate incoming data
incoming = generate_transactions(100, 2000)

# Introduce missing customer IDs
incoming.loc[3, "customer_id"] = None
incoming.loc[15, "customer_id"] = None

# Introduce duplicate transactions
incoming.loc[10, "transaction_id"] = incoming.loc[9, "transaction_id"]

# Introduce invalid transaction amounts
incoming.loc[20, "amount"] = -500
incoming.loc[25, "amount"] = 0

# Introduce an unusually high transaction
incoming.loc[30, "amount"] = 50000

# Introduce a missing transaction date
incoming.loc[40, "transaction_date"] = None

incoming.to_csv(DATA_DIR / "incoming_data.csv", index=False)

print("Data generated successfully!")
print(f"Historical records: {len(historical)}")
print(f"Incoming records: {len(incoming)}")
print(f"Files saved in: {DATA_DIR.resolve()}")
