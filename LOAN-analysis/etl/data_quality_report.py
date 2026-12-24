
import pandas as pd
from pathlib import Path
from logging_config import logger


# 1. PROJECT CONFIGURATION


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "datasets"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

quality_results = []



# 2. DATA QUALITY CHECK FUNCTION


def add_result(dataset, check_name, total_records,
               failed_records, status):

    quality_results.append({
        "dataset": dataset,
        "check_name": check_name,
        "total_records": total_records,
        "failed_records": failed_records,
        "status": status
    })


def validate_check(dataset, check_name, total, failed):

    status = "PASS" if failed == 0 else "FAIL"

    add_result(dataset, check_name, total, failed, status)

    logger.info(
        "%s | %s | Failed records: %s",
        dataset, check_name, failed
    )



# 3. DATA QUALITY ANALYSIS


def check_data_quality():

    logger.info("STARTING DATA QUALITY CHECKS")

    customers = pd.read_csv(DATA_DIR / "customers.csv")
    loans = pd.read_csv(DATA_DIR / "loans.csv")
    payments = pd.read_csv(DATA_DIR / "payments.csv")

    datasets = {
        "customers": customers,
        "loans": loans,
        "payments": payments
    }

    # Missing value checks
    for name, df in datasets.items():

        missing = int(df.isnull().sum().sum())

        validate_check(
            name,
            "Missing Values",
            len(df),
            missing
        )

    # Exact duplicate checks
    for name, df in datasets.items():

        duplicates = int(df.duplicated().sum())

        validate_check(
            name,
            "Exact Duplicate Records",
            len(df),
            duplicates
        )

    # Primary key checks
    primary_keys = {
        "customers": (customers, "customer_id"),
        "loans": (loans, "loan_id"),
        "payments": (payments, "payment_id")
    }

    for name, (df, key) in primary_keys.items():

        failed = int(df[key].duplicated().sum())

        validate_check(
            name,
            "Duplicate Primary Keys",
            len(df),
            failed
        )

    # Referential integrity checks
    invalid_customers = int(
        (~loans["customer_id"].isin(
            customers["customer_id"]
        )).sum()
    )

    validate_check(
        "loans",
        "Customer Foreign Key Validation",
        len(loans),
        invalid_customers
    )

    invalid_loans = int(
        (~payments["loan_id"].isin(
            loans["loan_id"]
        )).sum()
    )

    validate_check(
        "payments",
        "Loan Foreign Key Validation",
        len(payments),
        invalid_loans
    )

    # Numeric validation
    numeric_rules = {
        "customers": (customers, {
            "age": lambda s: s <= 0,
            "income": lambda s: s < 0
        }),
        "loans": (loans, {
            "loan_amount": lambda s: s <= 0,
            "interest_rate": lambda s: s < 0,
            "tenure_months": lambda s: s <= 0
        }),
        "payments": (payments, {
            "amount_paid": lambda s: s < 0,
            "late_payment_flag": lambda s: ~s.isin([0, 1])
        })
    }

    for name, (df, rules) in numeric_rules.items():

        for column, rule in rules.items():

            values = pd.to_numeric(
                df[column], errors="coerce"
            )

            failed = int(
                (values.isna() | rule(values)).sum()
            )

            validate_check(
                name,
                f"Numeric Validation: {column}",
                len(df),
                failed
            )

    # Date validation
    date_rules = {
        "loans": (loans, "disbursed_date"),
        "payments": (payments, "payment_date")
    }

    for name, (df, column) in date_rules.items():

        dates = pd.to_datetime(
            df[column],
            dayfirst=True,
            errors="coerce"
        )

        failed = int(dates.isna().sum())

        validate_check(
            name,
            f"Date Validation: {column}",
            len(df),
            failed
        )

    # Loan status validation
    valid_statuses = [
    "Approved",
    "Rejected",
    "Closed",
    "Defaulted"
]

    loan_status = loans["loan_status"].astype(str).str.strip().str.title()

    invalid_status = int(
        (~loan_status.isin(valid_statuses)).sum()
    )

    validate_check(
        "loans",
        "Loan Status Validation",
        len(loans),
        invalid_status
    )



# 4. GENERATE QUALITY REPORT


def generate_report():

    report = pd.DataFrame(quality_results)

    report["quality_score"] = (
        (report["total_records"] - report["failed_records"])
        / report["total_records"].replace(0, 1) * 100
    ).round(2)

    report_path = REPORT_DIR / "data_quality_report.csv"

    report.to_csv(report_path, index=False)

    logger.info("DATA QUALITY REPORT GENERATED: %s", report_path)

    print("\nDATA QUALITY REPORT")
    print(report.to_string(index=False))

    return report



# 5. MAIN EXECUTION


if __name__ == "__main__":

    try:
        check_data_quality()
        report = generate_report()

        logger.info("DATA QUALITY ANALYSIS COMPLETED")

    except Exception:
        logger.exception("DATA QUALITY CHECK FAILED")
        raise
