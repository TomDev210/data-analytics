
-- PHASE 3: ADVANCED CUSTOMER ANALYTICS

USE banking_dw;

-- 1. CUSTOMER DISTRIBUTION BY EMPLOYMENT

SELECT
    employment_type,
    COUNT(*) AS total_customers,
    ROUND(AVG(income), 2) AS average_income,
    SUM(income) AS total_income
FROM DimCustomer
GROUP BY employment_type
ORDER BY total_customers DESC;


-- 2. CUSTOMER SEGMENTATION BY AGE

SELECT
    CASE
        WHEN age < 25 THEN 'Young Customers'
        WHEN age BETWEEN 25 AND 35 THEN 'Early Career'
        WHEN age BETWEEN 36 AND 45 THEN 'Mid Career'
        WHEN age BETWEEN 46 AND 60 THEN 'Senior'
        ELSE 'Above 60'
    END AS age_segment,

    COUNT(*) AS total_customers,
    ROUND(AVG(income), 2) AS average_income

FROM DimCustomer
GROUP BY age_segment
ORDER BY total_customers DESC;


-- 3. CUSTOMER SEGMENTATION BY INCOME

SELECT
    CASE
        WHEN income < 300000 THEN 'Low Income'
        WHEN income BETWEEN 300000 AND 600000 THEN 'Middle Income'
        WHEN income BETWEEN 600001 AND 1000000 THEN 'High Income'
        ELSE 'Very High Income'
    END AS income_segment,

    COUNT(*) AS total_customers,
    ROUND(AVG(income), 2) AS average_income

FROM DimCustomer
GROUP BY income_segment
ORDER BY total_customers DESC;


-- 4. CUSTOMER LOAN PORTFOLIO

SELECT
    c.customer_id,
    c.customer_name,
    c.city,
    c.employment_type,

    COUNT(f.loan_id) AS total_loans,

    SUM(f.loan_amount) AS total_borrowed,

    ROUND(AVG(f.loan_amount), 2) AS average_loan_amount

FROM DimCustomer c

LEFT JOIN FactLoan f
    ON c.customer_key = f.customer_key

GROUP BY
    c.customer_id,
    c.customer_name,
    c.city,
    c.employment_type

ORDER BY total_borrowed DESC;


-- 5. TOP 10 CUSTOMERS BY LOAN AMOUNT

SELECT
    c.customer_id,
    c.customer_name,
    c.city,
    COUNT(f.loan_id) AS total_loans,
    SUM(f.loan_amount) AS total_loan_amount

FROM DimCustomer c

JOIN FactLoan f
    ON c.customer_key = f.customer_key

GROUP BY
    c.customer_id,
    c.customer_name,
    c.city

ORDER BY total_loan_amount DESC

LIMIT 10;


-- 6. CUSTOMER PAYMENT PERFORMANCE

SELECT
    c.customer_id,
    c.customer_name,

    COUNT(p.payment_id) AS total_payments,

    SUM(p.amount_paid) AS total_paid,

    SUM(
        CASE
            WHEN p.late_payment_flag = 1
            THEN 1 ELSE 0
        END
    ) AS late_payments,

    ROUND(
        SUM(
            CASE
                WHEN p.late_payment_flag = 1
                THEN 1 ELSE 0
            END
        ) * 100.0 / NULLIF(COUNT(p.payment_id), 0),
        2
    ) AS late_payment_percentage

FROM DimCustomer c

LEFT JOIN FactPayment p
    ON c.customer_key = p.customer_key

GROUP BY
    c.customer_id,
    c.customer_name

ORDER BY late_payment_percentage DESC;


-- 7. CUSTOMER LOAN STATUS DISTRIBUTION

SELECT
    c.employment_type,
    s.loan_status,

    COUNT(f.loan_id) AS total_loans,

    SUM(f.loan_amount) AS total_loan_amount

FROM FactLoan f

JOIN DimCustomer c
    ON f.customer_key = c.customer_key

JOIN DimLoanStatus s
    ON f.status_key = s.status_key

GROUP BY
    c.employment_type,
    s.loan_status

ORDER BY
    c.employment_type,
    total_loans DESC;


-- 8. CUSTOMER RISK CLASSIFICATION

SELECT
    c.customer_id,
    c.customer_name,

    COUNT(DISTINCT f.loan_id) AS total_loans,

    SUM(
        CASE
            WHEN s.loan_status = 'Defaulted'
            THEN 1 ELSE 0
        END
    ) AS defaulted_loans,

    COUNT(DISTINCT p.payment_id) AS total_payments,

    SUM(
        CASE
            WHEN p.late_payment_flag = 1
            THEN 1 ELSE 0
        END
    ) AS late_payments,

    CASE
        WHEN SUM(
            CASE
                WHEN s.loan_status = 'Defaulted'
                THEN 1 ELSE 0
            END
        ) > 0
        THEN 'Observed Default'

        WHEN SUM(
            CASE
                WHEN p.late_payment_flag = 1
                THEN 1 ELSE 0
            END
        ) > 0
        THEN 'Late Payment History'

        ELSE 'No Recorded Default or Late Payment'
    END AS customer_risk_category

FROM DimCustomer c

LEFT JOIN FactLoan f
    ON c.customer_key = f.customer_key

LEFT JOIN DimLoanStatus s
    ON f.status_key = s.status_key

LEFT JOIN FactPayment p
    ON f.loan_id = p.loan_id

GROUP BY
    c.customer_id,
    c.customer_name

ORDER BY defaulted_loans DESC, late_payments DESC;


-- 9. CUSTOMER VALUE SEGMENTATION

SELECT
    c.customer_id,
    c.customer_name,

    SUM(f.loan_amount) AS total_loan_amount,

    CASE
        WHEN SUM(f.loan_amount) >= 4000000
            THEN 'High Loan Exposure'

        WHEN SUM(f.loan_amount) >= 2000000
            THEN 'Medium Loan Exposure'

        WHEN SUM(f.loan_amount) > 0
            THEN 'Low Loan Exposure'

        ELSE 'No Recorded Loan'
    END AS loan_value_segment

FROM DimCustomer c

LEFT JOIN FactLoan f
    ON c.customer_key = f.customer_key

GROUP BY
    c.customer_id,
    c.customer_name

ORDER BY total_loan_amount DESC;


