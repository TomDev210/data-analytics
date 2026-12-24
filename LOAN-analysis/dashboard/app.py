
import streamlit as st
import pandas as pd
import plotly.express as px

from sqlalchemy import create_engine, URL


# PAGE CONFIGURATION


st.set_page_config(
    page_title="Banking Loan Analytics",
    page_icon="🏦",
    layout="wide"
)


# SESSION STATE


if "connected" not in st.session_state:
    st.session_state.connected = False

if "loan_data" not in st.session_state:
    st.session_state.loan_data = None



# DATABASE LOGIN PAGE


def login_page():

    st.title("🏦 Banking Loan Analytics")
    st.subheader("Welcome to the Banking Analytics Portal")

    st.write(
        "Connect to your banking data warehouse "
        "to access loan portfolio analytics."
    )

    st.divider()

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:

        st.markdown("### Database Login")

        host = st.text_input("MySQL Host", "localhost")
        username = st.text_input("Username", "root")
        password = st.text_input(
            "Password",
            type="password"
        )

        database = st.text_input(
            "Database Name",
            "banking_dw"
        )

        if st.button("Connect & Open Dashboard", use_container_width=True):

            try:

                connection_url = URL.create(
                    drivername="mysql+pymysql",
                    username=username,
                    password=password,
                    host=host,
                    database=database
                )

                engine = create_engine(connection_url)

                query = """
                SELECT
                    fl.loan_id,
                    dc.customer_id,
                    dc.customer_name,
                    dc.age,
                    dc.income,
                    dc.city,
                    dc.employment_type,
                    fl.loan_amount,
                    fl.interest_rate,
                    fl.tenure_months,
                    dd.full_date,
                    dd.year,
                    dls.loan_status

                FROM FactLoan fl

                JOIN DimCustomer dc
                    ON fl.customer_key = dc.customer_key

                JOIN DimLoanStatus dls
                    ON fl.status_key = dls.status_key

                JOIN DimDate dd
                    ON fl.date_key = dd.date_key
                """

                df = pd.read_sql(query, engine)

                engine.dispose()

                if df.empty:
                    st.warning("No loan records found.")
                else:
                    st.session_state.loan_data = df
                    st.session_state.connected = True
                    st.rerun()

            except Exception as e:
                st.error(f"Database connection failed: {e}")



# DASHBOARD PAGE


def dashboard_page():

    df = st.session_state.loan_data.copy()

    # Sidebar
    st.sidebar.title("🏦 Banking Analytics")

    st.sidebar.success("Database Connected")

    page = st.sidebar.radio(
        "Navigation",
        [
            "Overview",
            "Loan Status Analysis",
            "City Analysis",
            "Customer Analysis",
            "Loan Distribution"
        ]
    )

    if st.sidebar.button("Logout"):
        st.session_state.connected = False
        st.session_state.loan_data = None
        st.rerun()

    st.title("Banking Loan Analytics Dashboard")

    st.caption("Loan portfolio monitoring and business intelligence")

    st.divider()

    
    # OVERVIEW
    

    if page == "Overview":

        st.subheader("Loan Portfolio Overview")

        total_loans = len(df)
        total_amount = df["loan_amount"].sum()

        approved = (df["loan_status"] == "Approved").sum()
        defaulted = (df["loan_status"] == "Defaulted").sum()
        closed = (df["loan_status"] == "Closed").sum()

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Loans", f"{total_loans:,}")
        col2.metric("Total Loan Amount", f"₹{total_amount:,.0f}")
        col3.metric("Approved Loans", f"{approved:,}")
        col4.metric("Defaulted Loans", f"{defaulted:,}")

        st.divider()

        left, right = st.columns(2)

        # Donut chart
        with left:

            st.subheader("Loan Status Distribution")

            status = df["loan_status"].value_counts().reset_index()
            status.columns = ["Loan Status", "Count"]

            fig = px.pie(
                status,
                names="Loan Status",
                values="Count",
                hole=0.5,
                title="Loan Status Breakdown"
            )

            st.plotly_chart(fig, use_container_width=True)

        # City bar chart
        with right:

            st.subheader("Loan Amount by City")

            city = (
                df.groupby("city")["loan_amount"]
                .sum()
                .reset_index()
                .sort_values("loan_amount")
            )

            fig = px.bar(
                city,
                x="loan_amount",
                y="city",
                orientation="h",
                title="City-wise Loan Amount",
                labels={
                    "loan_amount": "Loan Amount",
                    "city": "City"
                }
            )

            st.plotly_chart(fig, use_container_width=True)

        # Annual line chart
        st.subheader("Yearly Loan Trends")

        yearly = (
            df.groupby("year")["loan_amount"]
            .sum()
            .reset_index()
        )

        fig = px.line(
            yearly,
            x="year",
            y="loan_amount",
            markers=True,
            title="Yearly Loan Amount Trend"
        )

        st.plotly_chart(fig, use_container_width=True)

    
    # LOAN STATUS ANALYSIS
    

    elif page == "Loan Status Analysis":

        st.subheader("Loan Status Analysis")

        status = df["loan_status"].value_counts().reset_index()
        status.columns = ["Status", "Count"]

        col1, col2 = st.columns(2)

        with col1:

            fig = px.pie(
                status,
                names="Status",
                values="Count",
                title="Loan Status Pie Chart"
            )

            st.plotly_chart(fig, use_container_width=True)

        with col2:

            fig = px.bar(
                status,
                x="Status",
                y="Count",
                color="Status",
                title="Loan Status Comparison"
            )

            st.plotly_chart(fig, use_container_width=True)

        st.dataframe(status, use_container_width=True)

    
    # CITY ANALYSIS
    

    elif page == "City Analysis":

        st.subheader("Geographical Loan Analysis")

        city_data = (
            df.groupby("city")
            .agg(
                Total_Loans=("loan_id", "count"),
                Total_Amount=("loan_amount", "sum")
            )
            .reset_index()
        )

        col1, col2 = st.columns(2)

        with col1:

            fig = px.bar(
                city_data,
                x="city",
                y="Total_Loans",
                title="Number of Loans by City"
            )

            st.plotly_chart(fig, use_container_width=True)

        with col2:

            fig = px.pie(
                city_data,
                names="city",
                values="Total_Amount",
                title="Loan Amount Share by City",
                hole=0.4
            )

            st.plotly_chart(fig, use_container_width=True)

    
    # CUSTOMER ANALYSIS
    

    elif page == "Customer Analysis":

        st.subheader("Customer Analysis")

        col1, col2 = st.columns(2)

        with col1:

            employment = (
                df["employment_type"]
                .value_counts()
                .reset_index()
            )

            employment.columns = ["Employment", "Customers"]

            fig = px.pie(
                employment,
                names="Employment",
                values="Customers",
                title="Employment Distribution"
            )

            st.plotly_chart(fig, use_container_width=True)

        with col2:

            fig = px.histogram(
                df,
                x="age",
                nbins=15,
                title="Customer Age Distribution"
            )

            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Income vs Loan Amount")

        fig = px.scatter(
            df,
            x="income",
            y="loan_amount",
            color="employment_type",
            title="Customer Income and Loan Amount"
        )

        st.plotly_chart(fig, use_container_width=True)

    
    # LOAN DISTRIBUTION
    

    elif page == "Loan Distribution":

        st.subheader("Loan Distribution Analysis")

        col1, col2 = st.columns(2)

        with col1:

            fig = px.histogram(
                df,
                x="loan_amount",
                nbins=20,
                title="Loan Amount Distribution"
            )

            st.plotly_chart(fig, use_container_width=True)

        with col2:

            fig = px.box(
                df,
                x="loan_status",
                y="interest_rate",
                title="Interest Rate by Loan Status"
            )

            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Loan Records")

        st.dataframe(df, use_container_width=True)



# APPLICATION CONTROL


if st.session_state.connected:
    dashboard_page()
else:
    login_page()
