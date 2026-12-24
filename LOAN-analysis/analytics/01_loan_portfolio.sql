
-- BANKING LOAN PORTFOLIO ANALYSIS

USE banking_dw;

-- 1. TOTAL LOANS AND DISBURSED AMOUNT

SELECT
    COUNT(*) AS total_loans,
    SUM(loan_amount) AS total_disbursed_amount,
    AVG(loan_amount) AS average_loan_amount,
    MIN(loan_amount) AS minimum_loan_amount,
    MAX(loan_amount) AS maximum_loan_amount
FROM FactLoan;


-- 2. LOAN DISTRIBUTION BY STATUS

SELECT
    s.loan_status,
    COUNT(f.loan_id) AS total_loans,
    SUM(f.loan_amount) AS total_loan_amount,
    ROUND(
        COUNT(f.loan_id) * 100.0 /
        (SELECT COUNT(*) FROM FactLoan), 2
    ) AS loan_percentage
FROM FactLoan f
JOIN DimLoanStatus s
    ON f.status_key = s.status_key
GROUP BY s.loan_status
ORDER BY total_loans DESC;


-- 3. LOAN AMOUNT BY EMPLOYMENT TYPE

SELECT
    c.employment_type,
    COUNT(f.loan_id) AS total_loans,
    SUM(f.loan_amount) AS total_disbursed,
    ROUND(AVG(f.loan_amount), 2) AS average_loan
FROM FactLoan f
JOIN DimCustomer c
    ON f.customer_key = c.customer_key
GROUP BY c.employment_type
ORDER BY total_disbursed DESC;


-- 4. LOAN DISTRIBUTION BY CITY

SELECT
    c.city,
    COUNT(f.loan_id) AS total_loans,
    SUM(f.loan_amount) AS total_disbursed
FROM FactLoan f
JOIN DimCustomer c
    ON f.customer_key = c.customer_key
GROUP BY c.city
ORDER BY total_disbursed DESC;


-- 5. LOAN AMOUNT BY YEAR

SELECT
    d.year,
    COUNT(f.loan_id) AS total_loans,
    SUM(f.loan_amount) AS total_disbursed
FROM FactLoan f
JOIN DimDate d
    ON f.date_key = d.date_key
GROUP BY d.year
ORDER BY d.year;
