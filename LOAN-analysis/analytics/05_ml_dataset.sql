USE banking_dw;

SELECT
    fl.loan_id,
    dc.customer_id,
    dc.age,
    dc.income,
    dc.city,
    dc.employment_type,
    fl.loan_amount,
    fl.interest_rate,
    fl.tenure_months,
    dd.year AS disbursed_year,
    dls.loan_status,

    CASE
        WHEN dls.loan_status = 'Defaulted' THEN 1
        ELSE 0
    END AS default_flag

FROM FactLoan fl

JOIN DimCustomer dc
    ON fl.customer_key = dc.customer_key

JOIN DimLoanStatus dls
    ON fl.status_key = dls.status_key

JOIN DimDate dd
    ON fl.date_key = dd.date_key

WHERE dls.loan_status IN ('Approved', 'Closed', 'Defaulted');