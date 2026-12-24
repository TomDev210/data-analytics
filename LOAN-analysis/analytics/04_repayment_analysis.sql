
-- PHASE 4: REPAYMENT & COLLECTION ANALYTICS


USE banking_dw;


-- 1. OVERALL PAYMENT SUMMARY

SELECT
    COUNT(*) AS total_payments,
    SUM(amount_paid) AS total_collections,
    ROUND(AVG(amount_paid), 2) AS average_payment,
    MIN(amount_paid) AS minimum_payment,
    MAX(amount_paid) AS maximum_payment
FROM FactPayment;


-- 2. ON-TIME VS LATE PAYMENTS

SELECT
    CASE
        WHEN late_payment_flag = 1 THEN 'Late Payment'
        ELSE 'On-Time Payment'
    END AS payment_status,

    COUNT(*) AS total_payments,
    SUM(amount_paid) AS total_amount,

    ROUND(
        COUNT(*) * 100.0 /
        NULLIF((SELECT COUNT(*) FROM FactPayment), 0),
        2
    ) AS payment_percentage

FROM FactPayment
GROUP BY late_payment_flag;


-- 3. LATE PAYMENT ANALYSIS BY CITY

SELECT
    c.city,

    COUNT(p.payment_id) AS total_payments,

    SUM(
        CASE WHEN p.late_payment_flag = 1
        THEN 1 ELSE 0 END
    ) AS late_payments,

    ROUND(
        SUM(
            CASE WHEN p.late_payment_flag = 1
            THEN 1 ELSE 0 END
        ) * 100.0 /
        NULLIF(COUNT(p.payment_id), 0),
        2
    ) AS late_payment_rate

FROM FactPayment p

JOIN DimCustomer c
    ON p.customer_key = c.customer_key

GROUP BY c.city

ORDER BY late_payment_rate DESC;


-- 4. MONTHLY PAYMENT COLLECTION TRENDS

SELECT
    d.year,
    d.month,
    d.month_name,

    COUNT(p.payment_id) AS total_payments,

    SUM(p.amount_paid) AS monthly_collections,

    ROUND(AVG(p.amount_paid), 2) AS average_payment

FROM FactPayment p

JOIN DimDate d
    ON p.date_key = d.date_key

GROUP BY
    d.year,
    d.month,
    d.month_name

ORDER BY d.year, d.month;


-- 5. PAYMENT PERFORMANCE BY EMPLOYMENT TYPE

SELECT
    c.employment_type,

    COUNT(p.payment_id) AS total_payments,

    SUM(p.amount_paid) AS total_collections,

    SUM(
        CASE WHEN p.late_payment_flag = 1
        THEN 1 ELSE 0 END
    ) AS late_payments,

    ROUND(
        SUM(
            CASE WHEN p.late_payment_flag = 1
            THEN 1 ELSE 0 END
        ) * 100.0 /
        NULLIF(COUNT(p.payment_id), 0),
        2
    ) AS late_payment_rate

FROM FactPayment p

JOIN DimCustomer c
    ON p.customer_key = c.customer_key

GROUP BY c.employment_type

ORDER BY late_payment_rate DESC;


-- 6. LOAN-WISE REPAYMENT SUMMARY

SELECT
    f.loan_id,

    c.customer_name,

    f.loan_amount,

    COUNT(p.payment_id) AS payment_count,

    SUM(p.amount_paid) AS total_amount_paid,

    SUM(
        CASE WHEN p.late_payment_flag = 1
        THEN 1 ELSE 0 END
    ) AS late_payments

FROM FactLoan f

JOIN DimCustomer c
    ON f.customer_key = c.customer_key

LEFT JOIN FactPayment p
    ON f.loan_id = p.loan_id

GROUP BY
    f.loan_id,
    c.customer_name,
    f.loan_amount

ORDER BY total_amount_paid DESC;


-- 7. PAYMENT COLLECTION BY YEAR

SELECT
    d.year,

    COUNT(p.payment_id) AS total_payments,

    SUM(p.amount_paid) AS annual_collections,

    ROUND(AVG(p.amount_paid), 2) AS average_payment

FROM FactPayment p

JOIN DimDate d
    ON p.date_key = d.date_key

GROUP BY d.year

ORDER BY d.year;


-- 8. TOP 10 CUSTOMERS BY PAYMENT COLLECTION

SELECT
    c.customer_id,
    c.customer_name,

    COUNT(p.payment_id) AS total_payments,

    SUM(p.amount_paid) AS total_collections

FROM FactPayment p

JOIN DimCustomer c
    ON p.customer_key = c.customer_key

GROUP BY
    c.customer_id,
    c.customer_name

ORDER BY total_collections DESC

LIMIT 10;


-- 9. LATE PAYMENT AMOUNT ANALYSIS

SELECT
    late_payment_flag,

    COUNT(*) AS payment_count,

    SUM(amount_paid) AS total_amount,

    ROUND(AVG(amount_paid), 2) AS average_amount

FROM FactPayment

GROUP BY late_payment_flag;


-- 10. OVERALL COLLECTION PERFORMANCE

SELECT

    COUNT(*) AS total_payments,

    SUM(amount_paid) AS total_collections,

    SUM(
        CASE WHEN late_payment_flag = 1
        THEN 1 ELSE 0 END
    ) AS late_payments,

    SUM(
        CASE WHEN late_payment_flag = 0
        THEN 1 ELSE 0 END
    ) AS on_time_payments,

    ROUND(
        SUM(
            CASE WHEN late_payment_flag = 1
            THEN 1 ELSE 0 END
        ) * 100.0 /
        NULLIF(COUNT(*), 0),
        2
    ) AS late_payment_percentage

FROM FactPayment;


