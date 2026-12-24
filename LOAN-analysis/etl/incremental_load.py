
import pandas as pd
import os

from pathlib import Path
from datetime import datetime

from sqlalchemy import create_engine, URL, text
from dotenv import load_dotenv

from logging_config import logger



# 1. DATABASE CONFIGURATION


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "datasets"

load_dotenv(BASE_DIR / ".env")

connection_url = URL.create(
    "mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "3306")),
    database=os.getenv("DB_NAME", "loan_demo")
)

engine = create_engine(connection_url)



# 2. EXTRACT DATA


def extract_data():

    logger.info("EXTRACTING CSV DATA")

    customers = pd.read_csv(DATA_DIR / "customers.csv")
    loans = pd.read_csv(DATA_DIR / "loans.csv")
    payments = pd.read_csv(DATA_DIR / "payments.csv")

    logger.info("Customers: %s", customers.shape)
    logger.info("Loans: %s", loans.shape)
    logger.info("Payments: %s", payments.shape)

    return customers, loans, payments



# 3. TRANSFORM DATA


def transform_data(customers, loans, payments):

    logger.info("TRANSFORMING DATA")

    for df in [customers, loans, payments]:

        df.columns = df.columns.str.strip()

        for col in df.select_dtypes(include="object").columns:
            df[col] = df[col].str.strip()

    customers = customers.drop_duplicates()
    loans = loans.drop_duplicates()
    payments = payments.drop_duplicates()

    # Numeric conversion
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
                    f"Invalid numeric data: {name}.{col}"
                )

    # Date conversion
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
        raise ValueError("Invalid loan dates")

    if payments["payment_date"].isna().any():
        raise ValueError("Invalid payment dates")

    # Relationship validation
    if not loans["customer_id"].isin(
        customers["customer_id"]
    ).all():
        raise ValueError("Invalid customer references")

    if not payments["loan_id"].isin(
        loans["loan_id"]
    ).all():
        raise ValueError("Invalid loan references")

    # Business validation
    valid_statuses = [
        "Approved", "Rejected", "Closed", "Defaulted"
    ]

    loans["loan_status"] = (
        loans["loan_status"].str.strip().str.title()
    )

    if not loans["loan_status"].isin(valid_statuses).all():
        raise ValueError("Invalid loan status")

    if not payments["late_payment_flag"].isin([0, 1]).all():
        raise ValueError("Invalid payment flag")

    # Standardize text
    customers["city"] = customers["city"].str.title()

    customers["employment_type"] = (
        customers["employment_type"].str.title()
    )

    logger.info("DATA TRANSFORMATION COMPLETED")

    return customers, loans, payments



# 4. LOAD DATA INTO STAGING TABLES


def load_staging(customers, loans, payments):

    logger.info("LOADING STAGING TABLES")

    with engine.begin() as connection:

        connection.execute(text("DELETE FROM stg_payments"))
        connection.execute(text("DELETE FROM stg_loans"))
        connection.execute(text("DELETE FROM stg_customers"))

        customers.to_sql(
            "stg_customers",
            con=connection,
            if_exists="append",
            index=False
        )

        loans.to_sql(
            "stg_loans",
            con=connection,
            if_exists="append",
            index=False
        )

        payments.to_sql(
            "stg_payments",
            con=connection,
            if_exists="append",
            index=False
        )

    logger.info("STAGING LOAD COMPLETED")



# 5. INCREMENTAL CUSTOMER LOAD


def incremental_customers():

    with engine.begin() as connection:

        result = connection.execute(text("""
            INSERT INTO customers_clean
            SELECT s.*
            FROM stg_customers s
            LEFT JOIN customers_clean t
            ON s.customer_id = t.customer_id
            WHERE t.customer_id IS NULL
        """))

        inserted = result.rowcount

        result = connection.execute(text("""
            UPDATE customers_clean t
            JOIN stg_customers s
            ON t.customer_id = s.customer_id
            SET
                t.name = s.name,
                t.age = s.age,
                t.income = s.income,
                t.city = s.city,
                t.employment_type = s.employment_type
            WHERE NOT (
                t.name <=> s.name
                AND t.age <=> s.age
                AND t.income <=> s.income
                AND t.city <=> s.city
                AND t.employment_type <=> s.employment_type
            )
        """))

        updated = result.rowcount

    logger.info(
        "CUSTOMERS | Inserted: %s | Updated: %s",
        inserted, updated
    )

    return inserted, updated



# 6. INCREMENTAL LOAN LOAD


def incremental_loans():

    with engine.begin() as connection:

        result = connection.execute(text("""
            INSERT INTO loans_clean
            SELECT s.*
            FROM stg_loans s
            LEFT JOIN loans_clean t
            ON s.loan_id = t.loan_id
            WHERE t.loan_id IS NULL
        """))

        inserted = result.rowcount

        result = connection.execute(text("""
            UPDATE loans_clean t
            JOIN stg_loans s
            ON t.loan_id = s.loan_id
            SET
                t.customer_id = s.customer_id,
                t.loan_amount = s.loan_amount,
                t.interest_rate = s.interest_rate,
                t.tenure_months = s.tenure_months,
                t.loan_status = s.loan_status,
                t.disbursed_date = s.disbursed_date
            WHERE NOT (
                t.customer_id <=> s.customer_id
                AND t.loan_amount <=> s.loan_amount
                AND t.interest_rate <=> s.interest_rate
                AND t.tenure_months <=> s.tenure_months
                AND t.loan_status <=> s.loan_status
                AND t.disbursed_date <=> s.disbursed_date
            )
        """))

        updated = result.rowcount

    logger.info(
        "LOANS | Inserted: %s | Updated: %s",
        inserted, updated
    )

    return inserted, updated



# 7. INCREMENTAL PAYMENT LOAD


def incremental_payments():

    with engine.begin() as connection:

        result = connection.execute(text("""
            INSERT INTO payments_clean
            SELECT s.*
            FROM stg_payments s
            LEFT JOIN payments_clean t
            ON s.payment_id = t.payment_id
            WHERE t.payment_id IS NULL
        """))

        inserted = result.rowcount

        result = connection.execute(text("""
            UPDATE payments_clean t
            JOIN stg_payments s
            ON t.payment_id = s.payment_id
            SET
                t.loan_id = s.loan_id,
                t.payment_date = s.payment_date,
                t.amount_paid = s.amount_paid,
                t.late_payment_flag = s.late_payment_flag
            WHERE NOT (
                t.loan_id <=> s.loan_id
                AND t.payment_date <=> s.payment_date
                AND t.amount_paid <=> s.amount_paid
                AND t.late_payment_flag <=> s.late_payment_flag
            )
        """))

        updated = result.rowcount

    logger.info(
        "PAYMENTS | Inserted: %s | Updated: %s",
        inserted, updated
    )

    return inserted, updated



# 8. START ETL AUDIT


def start_audit():

    with engine.begin() as connection:

        result = connection.execute(
            text("""
                INSERT INTO etl_audit_log (
                    pipeline_name,
                    start_time,
                    execution_status
                )
                VALUES (
                    :pipeline_name,
                    :start_time,
                    :status
                )
            """),
            {
                "pipeline_name": "Banking Incremental ETL",
                "start_time": datetime.now(),
                "status": "RUNNING"
            }
        )

        return result.lastrowid



# 9. UPDATE ETL AUDIT


def update_audit(
    audit_id,
    inserted_records,
    updated_records,
    status,
    error_message=None
):

    with engine.begin() as connection:

        connection.execute(
            text("""
                UPDATE etl_audit_log
                SET
                    end_time = :end_time,
                    inserted_records = :inserted,
                    updated_records = :updated,
                    execution_status = :status,
                    error_message = :error
                WHERE audit_id = :audit_id
            """),
            {
                "end_time": datetime.now(),
                "inserted": inserted_records,
                "updated": updated_records,
                "status": status,
                "error": error_message,
                "audit_id": audit_id
            }
        )

    logger.info("ETL AUDIT UPDATED")



# 10. MAIN EXECUTION


def main():

    logger.info("========== INCREMENTAL ETL STARTED ==========")

    audit_id = start_audit()

    total_inserted = 0
    total_updated = 0

    try:

        customers, loans, payments = extract_data()

        customers, loans, payments = transform_data(
            customers, loans, payments
        )

        load_staging(customers, loans, payments)

        customer_counts = incremental_customers()
        loan_counts = incremental_loans()
        payment_counts = incremental_payments()

        total_inserted = sum([
            customer_counts[0],
            loan_counts[0],
            payment_counts[0]
        ])

        total_updated = sum([
            customer_counts[1],
            loan_counts[1],
            payment_counts[1]
        ])

        update_audit(
            audit_id,
            total_inserted,
            total_updated,
            "SUCCESS"
        )

        logger.info("INCREMENTAL ETL COMPLETED SUCCESSFULLY")

        print("\nINCREMENTAL ETL SUMMARY")
        print("Customers:", customer_counts)
        print("Loans:", loan_counts)
        print("Payments:", payment_counts)

        print("Total Inserted:", total_inserted)
        print("Total Updated:", total_updated)

    except Exception as error:

        logger.exception("INCREMENTAL ETL FAILED")

        update_audit(
            audit_id,
            total_inserted,
            total_updated,
            "FAILED",
            str(error)
        )

        raise

    finally:
        logger.info("========== INCREMENTAL ETL FINISHED ==========")



# 11. RUN PIPELINE


if __name__ == "__main__":
    main()
