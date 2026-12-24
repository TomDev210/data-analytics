
-- PHASE 2: DEFAULT RISK ANALYTICS

USE banking_dw;

-- 1. OVERALL LOAN DEFAULT RISK

SELECT
    COUNT(*) AS total_eligible_loans,

    SUM(
        CASE
            WHEN s.loan_status = 'Defaulted'
            THEN 1 ELSE 0
        END
    ) AS defaulted_loans,

    ROUND(
        SUM(
            CASE
                WHEN s.loan_status = 'Defaulted'
                THEN 1 ELSE 0
            END
        ) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS default_rate_percentage

FROM FactLoan f

JOIN DimLoanStatus s
    ON f.status_key = s.status_key

WHERE s.loan_status <> 'Rejected';



-- 2. DEFAULT RISK BY EMPLOYMENT TYPE


SELECT
    c.employment_type,

    COUNT(*) AS total_loans,

    SUM(
        CASE
            WHEN s.loan_status = 'Defaulted'
            THEN 1 ELSE 0
        END
    ) AS defaulted_loans,

    ROUND(
        SUM(
            CASE
                WHEN s.loan_status = 'Defaulted'
                THEN 1 ELSE 0
            END
        ) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS default_rate

FROM FactLoan f

JOIN DimCustomer c
    ON f.customer_key = c.customer_key

JOIN DimLoanStatus s
    ON f.status_key = s.status_key

WHERE s.loan_status <> 'Rejected'

GROUP BY c.employment_type

ORDER BY default_rate DESC;



-- 3. DEFAULT RISK BY CITY


SELECT
    c.city,

    COUNT(*) AS total_loans,

    SUM(
        CASE
            WHEN s.loan_status = 'Defaulted'
            THEN 1 ELSE 0
        END
    ) AS defaulted_loans,

    ROUND(
        SUM(
            CASE
                WHEN s.loan_status = 'Defaulted'
                THEN 1 ELSE 0
            END
        ) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS default_rate

FROM FactLoan f

JOIN DimCustomer c
    ON f.customer_key = c.customer_key

JOIN DimLoanStatus s
    ON f.status_key = s.status_key

WHERE s.loan_status <> 'Rejected'

GROUP BY c.city

ORDER BY default_rate DESC;



-- 4. DEFAULT RISK BY AGE GROUP


SELECT

    CASE
        WHEN c.age < 25 THEN 'Below 25'
        WHEN c.age BETWEEN 25 AND 35 THEN '25-35'
        WHEN c.age BETWEEN 36 AND 45 THEN '36-45'
        WHEN c.age BETWEEN 46 AND 60 THEN '46-60'
        ELSE 'Above 60'
    END AS age_group,

    COUNT(*) AS total_loans,

    SUM(
        CASE
            WHEN s.loan_status = 'Defaulted'
            THEN 1 ELSE 0
        END
    ) AS defaulted_loans,

    ROUND(
        SUM(
            CASE
                WHEN s.loan_status = 'Defaulted'
                THEN 1 ELSE 0
            END
        ) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS default_rate

FROM FactLoan f

JOIN DimCustomer c
    ON f.customer_key = c.customer_key

JOIN DimLoanStatus s
    ON f.status_key = s.status_key

WHERE s.loan_status <> 'Rejected'

GROUP BY age_group

ORDER BY default_rate DESC;



-- 5. DEFAULT RISK BY LOAN AMOUNT CATEGORY


SELECT

    CASE
        WHEN f.loan_amount < 1000000
            THEN 'Below 10 Lakhs'

        WHEN f.loan_amount BETWEEN 1000000 AND 2500000
            THEN '10-25 Lakhs'

        WHEN f.loan_amount BETWEEN 2500001 AND 4000000
            THEN '25-40 Lakhs'

        ELSE 'Above 40 Lakhs'
    END AS loan_category,

    COUNT(*) AS total_loans,

    SUM(
        CASE
            WHEN s.loan_status = 'Defaulted'
            THEN 1 ELSE 0
        END
    ) AS defaulted_loans,

    ROUND(
        SUM(
            CASE
                WHEN s.loan_status = 'Defaulted'
                THEN 1 ELSE 0
            END
        ) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS default_rate

FROM FactLoan f

JOIN DimLoanStatus s
    ON f.status_key = s.status_key

WHERE s.loan_status <> 'Rejected'

GROUP BY loan_category

ORDER BY default_rate DESC;



-- 6. DEFAULT RISK BY INTEREST RATE


SELECT

    CASE
        WHEN f.interest_rate < 8
            THEN 'Below 8%'

        WHEN f.interest_rate BETWEEN 8 AND 12
            THEN '8%-12%'

        WHEN f.interest_rate BETWEEN 12.01 AND 16
            THEN '12%-16%'

        ELSE 'Above 16%'
    END AS interest_category,

    COUNT(*) AS total_loans,

    SUM(
        CASE
            WHEN s.loan_status = 'Defaulted'
            THEN 1 ELSE 0
        END
    ) AS defaulted_loans,

    ROUND(
        SUM(
            CASE
                WHEN s.loan_status = 'Defaulted'
                THEN 1 ELSE 0
            END
        ) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS default_rate

FROM FactLoan f

JOIN DimLoanStatus s
    ON f.status_key = s.status_key

WHERE s.loan_status <> 'Rejected'

GROUP BY interest_category

ORDER BY default_rate DESC;



-- 7. DEFAULT RISK BY LOAN TENURE


SELECT

    CASE
        WHEN f.tenure_months <= 12
            THEN 'Short Term'

        WHEN f.tenure_months BETWEEN 13 AND 36
            THEN 'Medium Term'

        ELSE 'Long Term'
    END AS tenure_category,

    COUNT(*) AS total_loans,

    SUM(
        CASE
            WHEN s.loan_status = 'Defaulted'
            THEN 1 ELSE 0
        END
    ) AS defaulted_loans,

    ROUND(
        SUM(
            CASE
                WHEN s.loan_status = 'Defaulted'
                THEN 1 ELSE 0
            END
        ) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS default_rate

FROM FactLoan f

JOIN DimLoanStatus s
    ON f.status_key = s.status_key

WHERE s.loan_status <> 'Rejected'

GROUP BY tenure_category

ORDER BY default_rate DESC;

-- 8. DEFAULTED LOAN DETAILS

SELECT

    f.loan_id,

    c.customer_name,

    c.age,

    c.city,

    c.employment_type,

    f.loan_amount,

    f.interest_rate,

    f.tenure_months,

    s.loan_status

FROM FactLoan f

JOIN DimCustomer c
    ON f.customer_key = c.customer_key

JOIN DimLoanStatus s
    ON f.status_key = s.status_key

WHERE s.loan_status = 'Defaulted'

ORDER BY f.loan_amount DESC;

-- 9. DEFAULTED LOAN AMOUNT BY CITY

SELECT

    c.city,

    COUNT(*) AS defaulted_loans,

    SUM(f.loan_amount) AS defaulted_loan_amount,

    ROUND(AVG(f.loan_amount), 2)
        AS average_defaulted_loan

FROM FactLoan f

JOIN DimCustomer c
    ON f.customer_key = c.customer_key

JOIN DimLoanStatus s
    ON f.status_key = s.status_key

WHERE s.loan_status = 'Defaulted'

GROUP BY c.city

ORDER BY defaulted_loan_amount DESC;



-- 10. OVERALL DEFAULT RISK SUMMARY


SELECT

    COUNT(*) AS total_eligible_loans,

    SUM(
        CASE WHEN s.loan_status = 'Approved'
        THEN 1 ELSE 0 END
    ) AS approved_loans,

    SUM(
        CASE WHEN s.loan_status = 'Closed'
        THEN 1 ELSE 0 END
    ) AS closed_loans,

    SUM(
        CASE WHEN s.loan_status = 'Defaulted'
        THEN 1 ELSE 0 END
    ) AS defaulted_loans,

    ROUND(
        SUM(
            CASE WHEN s.loan_status = 'Defaulted'
            THEN 1 ELSE 0 END
        ) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS default_rate,

    SUM(
        CASE WHEN s.loan_status = 'Defaulted'
        THEN f.loan_amount ELSE 0 END
    ) AS total_defaulted_loan_amount

FROM FactLoan f

JOIN DimLoanStatus s
    ON f.status_key = s.status_key

WHERE s.loan_status <> 'Rejected';


