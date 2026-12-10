
# 📊 DataPulse
### Intelligent Data Quality & Anomaly Monitoring

DataPulse is a Python-based data quality monitoring system that
analyzes incoming datasets, identifies data quality issues,
detects unusual transaction patterns, and maintains batch-level
processing history using MySQL.

## 🚀 Project Overview

DataPulse simulates a real-world data monitoring workflow.

It compares incoming transaction data against historical data
and identifies problems that could affect downstream analytics
and business decisions.

## ✨ Key Features

- Missing value detection
- Duplicate transaction detection
- Invalid transaction amount detection
- Statistical anomaly detection
- Batch-level record count monitoring
- Batch tracking and history
- Duplicate batch prevention (idempotency)
- MySQL database storage
- Interactive Streamlit dashboard
- Severity-based investigation reports
- CSV report downloads

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Pandas | Data processing |
| MySQL | Relational database |
| MySQL Connector/Python | Database connectivity |
| Streamlit | Interactive dashboard |
| SQLite | Initial prototype and migration source |
| python-dotenv | Secure configuration |

## 🏗️ Project Architecture

1. Data Generator creates historical and incoming datasets.
2. Quality Engine performs data quality checks.
3. Main Pipeline processes incoming batches.
4. MySQL Database stores batches, transactions and issues.
5. Streamlit Dashboard displays analytics and investigation reports.

## 📁 Project Structure

DataPulse/
│
├── data/
│   ├── historical_data.csv
│   └── incoming_data.csv
│
├── reports/
│
├── main.py
├── data_generator.py
├── quality_engine.py
├── database.py
├── mysql_database.py
├── migrate_to_mysql.py
├── app.py
│
├── .env.example
├── .gitignore
└── README.md

## ⚙️ Installation and Setup

### 1. Clone the repository

git clone YOUR_GITHUB_REPOSITORY_URL
cd DataPulse

### 2. Create a virtual environment

python -m venv venv

### 3. Activate the environment

Windows PowerShell:

.\venv\Scripts\Activate.ps1

### 4. Install dependencies

pip install pandas streamlit mysql-connector-python python-dotenv

### 5. Configure environment variables

Create a `.env` file using `.env.example` as a template.

Enter your local MySQL credentials.

### 6. Create the MySQL database

CREATE DATABASE datapulse;

Create the required tables using the project schema.

### 7. Generate sample datasets

python data_generator.py

### 8. Run the pipeline

python main.py

### 9. Launch the dashboard

streamlit run app.py

## 📈 Example Results

The sample dataset demonstrates:

- 200 historical records
- 101 incoming records in the second batch
- 9 quality findings in each sample batch
- 8 affected transaction records per batch
- 92% clean record rate

These are demonstration results from synthetic data, not production data.

## 🔍 Database Design

The MySQL database contains three main tables:

- **batches:** Stores batch metadata and processing status.
- **transactions:** Stores incoming transaction records.
- **quality_issues:** Stores detected quality findings.

## 💡 What I Learned

- Building a data processing pipeline
- Performing data validation using Python and Pandas
- Designing relational database tables
- Integrating Python applications with MySQL
- Implementing batch tracking and idempotency
- Developing interactive data monitoring dashboards
- Managing application credentials securely

## 👩‍💻 Author

Soumya Sree Yede

B.Sc. Computer Science & Artificial Intelligence
