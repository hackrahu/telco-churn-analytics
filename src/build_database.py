"""Build the SQLite telecom database from the raw CSV file.

The raw file is one wide table. A real company would keep this information in several
related tables, so we split it into three:

    customers : who the customer is (demographics)
    services  : which services they use and how long they have been a customer
    accounts  : contract, billing, charges and whether they churned

Run from the project root:   python src/build_database.py
Output:                      data/raw/telco_churn.sqlite

Note: total_charges is stored as TEXT on purpose. In the source file it contains blank
strings for brand-new customers, and we want to practise cleaning that in Python.
"""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "raw" / "Telco-Customer-Churn.csv"
DB_PATH = ROOT / "data" / "raw" / "telco_churn.sqlite"

SCHEMA = """
DROP TABLE IF EXISTS accounts;
DROP TABLE IF EXISTS services;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id    TEXT PRIMARY KEY,
    gender         TEXT,
    senior_citizen INTEGER,
    partner        TEXT,
    dependents     TEXT
);

CREATE TABLE services (
    customer_id       TEXT PRIMARY KEY REFERENCES customers(customer_id),
    tenure            INTEGER,
    phone_service     TEXT,
    multiple_lines    TEXT,
    internet_service  TEXT,
    online_security   TEXT,
    online_backup     TEXT,
    device_protection TEXT,
    tech_support      TEXT,
    streaming_tv      TEXT,
    streaming_movies  TEXT
);

CREATE TABLE accounts (
    customer_id       TEXT PRIMARY KEY REFERENCES customers(customer_id),
    contract          TEXT,
    paperless_billing TEXT,
    payment_method    TEXT,
    monthly_charges   REAL,
    total_charges     TEXT,
    churn             TEXT
);
"""

TABLE_COLUMNS = {
    "customers": ["customerID", "gender", "SeniorCitizen", "Partner", "Dependents"],
    "services": ["customerID", "tenure", "PhoneService", "MultipleLines", "InternetService",
                 "OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport",
                 "StreamingTV", "StreamingMovies"],
    "accounts": ["customerID", "Contract", "PaperlessBilling", "PaymentMethod",
                 "MonthlyCharges", "TotalCharges", "Churn"],
}

SNAKE = {
    "customerID": "customer_id", "SeniorCitizen": "senior_citizen", "PhoneService": "phone_service",
    "MultipleLines": "multiple_lines", "InternetService": "internet_service",
    "OnlineSecurity": "online_security", "OnlineBackup": "online_backup",
    "DeviceProtection": "device_protection", "TechSupport": "tech_support",
    "StreamingTV": "streaming_tv", "StreamingMovies": "streaming_movies", "Contract": "contract",
    "PaperlessBilling": "paperless_billing", "PaymentMethod": "payment_method",
    "MonthlyCharges": "monthly_charges", "TotalCharges": "total_charges", "Churn": "churn",
}


def main() -> None:
    # dtype=str keeps total_charges exactly as in the file (including blank values)
    raw = pd.read_csv(CSV_PATH, dtype={"TotalCharges": str})
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(SCHEMA)
        for table, cols in TABLE_COLUMNS.items():
            part = raw[cols].rename(columns=SNAKE)
            part.to_sql(table, conn, if_exists="append", index=False)
            print(f"{table:10s} {len(part):,} rows")
    print("Database written to", DB_PATH)


if __name__ == "__main__":
    main()
