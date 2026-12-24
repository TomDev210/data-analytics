## Banking Loan Analysis 

An end-to-end banking loan analytics project that transforms raw loan, customer, and payment data into actionable business insights using Python, SQL, ETL, Data Warehousing, Machine Learning, and Streamlit. The project demonstrates a complete analytics workflow — from data extraction and quality validation to business analysis, predictive modelling, and interactive dashboard development.

## 📌 Project Overview

Financial institutions need to understand their loan portfolios, monitor repayment behaviour, identify potential default risks, and make data-driven decisions.

This project builds an end-to-end banking loan analytics solution to analyse customer profiles, loan performance, repayment patterns, and default risk.

It combines data engineering, business intelligence, and predictive analytics in a single project.

## 🏗️ Project Architecture

```text
Raw CSV Datasets
       |
       v
Data Extraction
       |
       v
Data Cleaning & Transformation
       |
       v
Data Quality Validation
       |
       v
MySQL Database
       |
       v
Incremental ETL Processing
       |
       v
Banking Data Warehouse
       |
       +--------------------+
       |                    |
       v                    v
   SQL Analytics       ML Dataset
                            |
                            v
                    Model Training
                            |
                            v
                  Default Prediction
                            |
                            v
                  Streamlit Dashboard
```

## 🔄 1. ETL Pipeline & Data Engineering

Developed a Python-based ETL pipeline to process raw banking datasets.

**Extraction**
- Imported customer, loan, and payment datasets from CSV files.
- Loaded source data into MySQL.

**Transformation**
- Cleaned and transformed raw datasets using Pandas.
- Validated primary keys and relationships.
- Applied business-rule validations.
- Checked data consistency and quality.

**Loading**
- Loaded transformed datasets into MySQL clean tables.
- Implemented staging tables for incremental processing.
- Compared existing and incoming records to identify new and modified records.
- Maintained ETL execution logs and audit records.

**Data Quality**
- Generated data quality reports.
- Validated missing values, duplicate records, and business rules.

## 🏛️ 2. Data Warehousing

Designed a dimensional data warehouse using MySQL.

**Dimension Tables**
- `DimCustomer` – Customer demographic and employment information.
- `DimDate` – Date, month, quarter, and year attributes.
- `DimLoanStatus` – Loan status classification.

**Fact Tables**
- `FactLoan` – Loan transaction and financial information.
- `FactPayment` – Payment transaction and repayment information.

The warehouse supports structured analytical queries and reporting across customer, loan, date, and payment dimensions.

## 📊 3. SQL Business Analysis

Developed SQL queries to answer important banking business questions.

**Loan Portfolio Analysis**
- Total loan records and loan amount analysis.
- Loan distribution by status.
- Loan analysis by employment type.
- City-wise loan distribution.
- Year-wise loan trends.

**Default Risk Analysis**
- Overall default rate.
- Default patterns by city and employment type.
- Default analysis by customer age group.
- Loan amount, interest rate, and tenure-based risk analysis.

**Customer Analysis**
- Customer segmentation.
- Customer employment distribution.
- Age and income analysis.
- Customer loan portfolio.
- Customer-level loan behaviour.

**Repayment Analysis**
- Total payment analysis.
- On-time and late-payment patterns.
- Monthly payment collection trends.
- City-wise repayment behaviour.
- Late-payment analysis.

## 🤖 4. Machine Learning – Loan Default Prediction

Developed a machine learning workflow to explore loan default prediction.

**Dataset Preparation**
- Created an ML dataset using SQL joins.
- Excluded rejected loans from model training.
- Created a binary target variable:
  - `1` – Default
  - `0` – Non-Default
- Checked missing values and class distribution.

**Machine Learning Algorithms**

1. Logistic Regression
2. Random Forest Classifier

Used preprocessing pipelines with feature scaling, one-hot encoding, and class weighting.

**Model Evaluation**

The models were evaluated using accuracy, precision, recall, F1-score, confusion matrix, and ROC-AUC.

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Accuracy | 65.73% | 95.80% |
| Default Precision | 0.02 | 0.00 |
| Default Recall | 0.17 | 0.00 |
| Default F1-score | 0.04 | 0.00 |
| ROC-AUC | 0.4063 | 0.4288 |

## 📈 5. Interactive Streamlit Dashboard

Developed an interactive dashboard using Streamlit and Plotly to explore banking loan data.

**Dashboard Features**

- Database connection interface.
- Loan portfolio overview.
- Key performance indicators.
- Loan status analysis.
- City-wise loan analysis.
- Customer analysis.
- Loan amount distribution.
- Interactive charts and data tables.

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/TomDev210/data-analytics.git
cd data-analytics/LOAN-analysis
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

Install the required packages:

```bash
pip install pandas numpy scikit-learn sqlalchemy pymysql streamlit plotly joblib matplotlib
```

### 4. Configure MySQL

- Start your MySQL server.
- Create the required databases.
- Configure your database credentials.
- Execute the SQL scripts in the appropriate order.
- Run the ETL pipeline to load and transform the datasets.

### 5. Run the Streamlit Dashboard

From the project root directory:

```bash
streamlit run dashboard/app.py
```

The dashboard will open in your browser.

From raw data to actionable insights — building data-driven banking solutions 🚀


⭐ If you find this project useful, feel free to explore the repository and its implementation.
