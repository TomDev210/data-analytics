
import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine, URL
from dotenv import load_dotenv
import os

from logging_config import logger



# 1. LOAD DATABASE CONFIGURATION


load_dotenv()

connection_url = URL.create(
    "mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "3306")),
    database=os.getenv("DB_NAME", "loan_demo")
)

engine = create_engine(connection_url)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "datasets"



# 2. EXTRACT - READ CSV FILES


def extract_data():
    logger.info("EXTRACTING DATA...")

    customers = pd.read_csv(DATA_DIR / "customers.csv")
    loans = pd.read_csv(DATA_DIR / "loans.csv")
    payments = pd.read_csv(DATA_DIR / "payments.csv")

    logger.info("Customers: %s", customers.shape)
    logger.info("Loans: %s", loans.shape)
    logger.info("Payments: %s", payments.shape)

    return customers, loans, payments



# 3. TRANSFORM - CLEAN THE DATA


def transform_data(customers, loans, payments):
    logger.info("TRANSFORMING DATA...")

    # Remove unnecessary spaces
    for df in [customers, loans, payments]:
        df.columns = df.columns.str.strip()

        for col in df.select_dtypes(include="object").columns:
            df[col] = df[col].str.strip()

    # Remove exact duplicates
    customers = customers.drop_duplicates()
    loans = loans.drop_duplicates()
    payments = payments.drop_duplicates()

    # Check duplicate primary keys
    for df, key in [
        (customers, "customer_id"),
        (loans, "loan_id"),
        (payments, "payment_id")
    ]:
        if df[key].duplicated().any():
            raise ValueError(f"Duplicate primary keys found: {key}")

    # Convert numeric columns
    numeric_columns = {
        "customers": (customers, ["customer_id", "age", "income"]),
        "loans": (loans, [
            "loan_id", "customer_id", "loan_amount",
            "interest_rate", "tenure_months"
        ]),
        "payments": (payments, [
            "payment_id", "loan_id", "amount_paid",
            "late_payment_flag"
        ])
    }

    for name, (df, columns) in numeric_columns.items():
        for col in columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

            if df[col].isna().any():
                raise ValueError(
                    f"Invalid or missing numeric values in {name}.{col}"
                )

    # Convert dates
    loans["disbursed_date"] = pd.to_datetime(
        loans["disbursed_date"],
        dayfirst=True,
        errors="coerce"
    )

    payments["payment_date"] = pd.to_datetime(
        payments["payment_date"],
        dayfirst=True,
        errors="coerce"
    )

    if loans["disbursed_date"].isna().any():
        raise ValueError("Invalid loan disbursement dates found")

    if payments["payment_date"].isna().any():
        raise ValueError("Invalid payment dates found")

    # Required fields validation
    required = {
        "customers": (customers, [
            "customer_id", "name", "age", "income",
            "city", "employment_type"
        ]),
        "loans": (loans, [
            "loan_id", "customer_id", "loan_amount",
            "interest_rate", "tenure_months",
            "loan_status", "disbursed_date"
        ]),
        "payments": (payments, [
            "payment_id", "loan_id", "payment_date",
            "amount_paid", "late_payment_flag"
        ])
    }

    for name, (df, columns) in required.items():
        if df[columns].isna().any().any():
            raise ValueError(f"Missing required data in {name}")

    # Validate customer relationships
    invalid_customers = ~loans["customer_id"].isin(
        customers["customer_id"]
    )

    # Validate loan relationships
    invalid_loans = ~payments["loan_id"].isin(
        loans["loan_id"]
    )

    if invalid_customers.any():
        raise ValueError("Loans contain unknown customer IDs")

    if invalid_loans.any():
        raise ValueError("Payments contain unknown loan IDs")

    # Validate late payment flag
    if not payments["late_payment_flag"].isin([0, 1]).all():
        raise ValueError("Invalid late payment flag")

    # Standardize text
    customers["name"] = customers["name"].str.strip()
    customers["city"] = customers["city"].str.title()

    customers["employment_type"] = (
        customers["employment_type"].str.strip().str.title()
    )

    loans["loan_status"] = (
        loans["loan_status"].str.strip().str.title()
    )

    logger.info("Data cleaning completed!")
    logger.info("Relationship validation successful!")

    return customers, loans, payments



# 4. LOAD - LOAD DATA INTO MYSQL


def load_data(customers, loans, payments):
    logger.info("LOADING DATA INTO MYSQL...")

    customers.to_sql(
        "customers_clean",
        con=engine,
        if_exists="replace",
        index=False
    )

    loans.to_sql(
        "loans_clean",
        con=engine,
        if_exists="replace",
        index=False
    )

    payments.to_sql(
        "payments_clean",
        con=engine,
        if_exists="replace",
        index=False
    )

    logger.info("All clean tables loaded successfully!")



# 5. MAIN ETL EXECUTION


def main():
    logger.info("========== BANKING ETL STARTED ==========")

    try:
        customers, loans, payments = extract_data()

        customers, loans, payments = transform_data(
            customers, loans, payments
        )

        load_data(customers, loans, payments)

        logger.info("ETL PIPELINE COMPLETED SUCCESSFULLY!")

    except Exception:
        logger.exception("ETL PIPELINE FAILED!")
        raise

    finally:
        logger.info("========== BANKING ETL FINISHED ==========")


if __name__ == "__main__":
    main()
