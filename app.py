import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------
st.set_page_config(
    page_title="Customer Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# --------------------------------
# LOAD DATA
# --------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("European_Bank.csv")
    df.columns = df.columns.str.strip()
    return df

try:
    df = load_data()
except Exception:
    st.error(
        "Dataset not found. Please check that "
        "European_Bank.csv is uploaded in your GitHub repository."
    )
    st.stop()

# --------------------------------
# DATA PREPARATION
# --------------------------------
required_columns = [
    "CustomerId", "Geography", "Gender", "Age",
    "CreditScore", "Balance", "NumOfProducts",
    "HasCrCard", "IsActiveMember", "EstimatedSalary",
    "Exited"
]

missing = [c for c in required_columns if c not in df.columns]

if missing:
    st.error(f"Missing columns in dataset: {missing}")
    st.stop()

df["Exited"] = pd.to_numeric(df["Exited"], errors="coerce")
df["IsActiveMember"] = pd.to_numeric(
    df["IsActiveMember"], errors="coerce"
)
df["NumOfProducts"] = pd.to_numeric(
    df["NumOfProducts"], errors="coerce"
)

df = df.dropna(subset=["Exited", "IsActiveMember", "NumOfProducts"])

# --------------------------------
# SIDEBAR FILTERS
# --------------------------------
st.sidebar.title("🎯 Dashboard Filters")

countries = ["All"] + sorted(df["Geography"].dropna().unique().tolist())
selected_country = st.sidebar.selectbox(
    "Select Country", countries
)

genders = ["All"] + sorted(df["Gender"].dropna().unique().tolist())
selected_gender = st.sidebar.selectbox(
    "Select Gender", genders
)

age_min = int(df["Age"].min())
age_max = int(df["Age"].max())

age_range = st.sidebar.slider(
    "Select Age Range",
    age_min,
    age_max,
    (age_min, age_max)
)

filtered = df[
    df["Age"].between(age_range[0], age_range[1])
].copy()

if selected_country != "All":
    filtered = filtered[
        filtered["Geography"] == selected_country
    ]

if selected_gender != "All":
    filtered = filtered[
        filtered["Gender"] == selected_gender
    ]

# --------------------------------
# DASHBOARD HEADER
# --------------------------------
st.title("📊 Customer Engagement & Product Utilization")
st.subheader("Analytics for Retention Strategy")
st.caption(
    "Understanding customer behaviour, product usage "
    "and customer churn."
)

st.divider()

# --------------------------------
# KEY PERFORMANCE INDICATORS
# --------------------------------
total_customers = len(filtered)
active_customers = int(
    (filtered["IsActiveMember"] == 1).sum()
)
churned_customers = int(
    (filtered["Exited"] == 1).sum()
)

retention_rate = (
    (total_customers - churned_customers) / total_customers * 100
    if total_customers > 0 else 0
)

churn_rate = (
    churned_customers / total_customers * 100
    if total_customers > 0 else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Customers", f"{total_customers:,}")
col2.metric("Active Members", f"{active_customers:,}")
col3.metric("Churn Rate", f"{churn_rate:.2f}%")
col4.metric("Retention Rate", f"{retention_rate:.2f}%")

st.divider()

if filtered.empty:
    st.warning("No customers found for the selected filters.")
    st.stop()

# --------------------------------
# CUSTOMER ENGAGEMENT ANALYSIS
# --------------------------------
st.header("1. Customer Engagement Analysis")

left, right = st.columns(2)

with left:
    engagement = (
        filtered["IsActiveMember"]
        .map({1: "Active", 0: "Inactive"})
        .value_counts()
        .rename_axis("Membership")
        .reset_index(name="Customers")
    )

    fig = px.pie(
        engagement,
        names="Membership",
        values="Customers",
        title="Active vs Inactive Customers",
        hole=0.45
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    gender_data = (
        filtered["Gender"]
        .value_counts()
        .rename_axis("Gender")
        .reset_index(name="Customers")
    )

    fig = px.bar(
        gender_data,
        x="Gender",
        y="Customers",
        color="Gender",
        title="Customer Distribution by Gender",
        text="Customers"
    )
    st.plotly_chart(fig, use_container_width=True)

# --------------------------------
# PRODUCT UTILIZATION
# --------------------------------
st.header("2. Product Utilization Analysis")

product_data = (
    filtered["NumOfProducts"]
    .value_counts()
    .sort_index()
    .rename_axis("Number of Products")
    .reset_index(name="Customers")
)

fig = px.bar(
    product_data,
    x="Number of Products",
    y="Customers",
    color="Number of Products",
    title="Customers by Number of Products Used",
    text="Customers"
)
st.plotly_chart(fig, use_container_width=True)

st.caption(
    "Product utilization represents the number of bank products "
    "held by each customer."
)

# --------------------------------
# CUSTOMER CHURN ANALYSIS
# --------------------------------
st.header("3. Customer Churn Analysis")

churn_data = filtered.copy()
churn_data["Customer Status"] = churn_data["Exited"].map(
    {1: "Exited", 0: "Retained"}
)

left, right = st.columns(2)

with left:
    churn_counts = (
        churn_data["Customer Status"]
        .value_counts()
        .rename_axis("Status")
        .reset_index(name="Customers")
    )

    fig = px.pie(
        churn_counts,
        names="Status",
        values="Customers",
        title="Retained vs Exited Customers",
        hole=0.4
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    fig = px.histogram(
        churn_data,
        x="Age",
        color="Customer Status",
        barmode="group",
        title="Customer Churn by Age"
    )
    st.plotly_chart(fig, use_container_width=True)

# --------------------------------
# GEOGRAPHICAL ANALYSIS
# --------------------------------
st.header("4. Geographical Analysis")

geo_data = (
    filtered.groupby("Geography")
    .agg(
        Customers=("CustomerId", "count"),
        Churned=("Exited", "sum")
    )
    .reset_index()
)

fig = px.bar(
    geo_data,
    x="Geography",
    y="Customers",
    color="Geography",
    text="Customers",
    title="Customers by Country"
)
st.plotly_chart(fig, use_container_width=True)

# --------------------------------
# CUSTOMER FINANCIAL ANALYSIS
# --------------------------------
st.header("5. Customer Financial Analysis")

left, right = st.columns(2)

with left:
    fig = px.histogram(
        filtered,
        x="CreditScore",
        title="Credit Score Distribution",
        nbins=25
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    fig = px.histogram(
        filtered,
        x="Balance",
        title="Customer Account Balance Distribution",
        nbins=25
    )
    st.plotly_chart(fig, use_container_width=True)

# --------------------------------
# RETENTION INSIGHTS
# --------------------------------
st.header("6. Customer Retention Insights")

if churn_rate > 0:
    st.write(
        f"• {churn_rate:.2f}% of the filtered customers have exited."
    )

st.write(
    f"• {active_customers:,} customers are active members."
)

if total_customers > 0:
    avg_products = filtered["NumOfProducts"].mean()
    st.write(
        f"• Average number of products per customer: "
        f"{avg_products:.2f}"
    )

    st.write(
        f"• Average customer age: "
        f"{filtered['Age'].mean():.1f} years."
    )

# --------------------------------
# CUSTOMER DATA TABLE
# --------------------------------
st.header("7. Customer Data")

display_columns = [
    c for c in [
        "CustomerId", "Geography", "Gender", "Age",
        "CreditScore", "Balance", "NumOfProducts",
        "IsActiveMember", "Exited"
    ] if c in filtered.columns
]

st.dataframe(
    filtered[display_columns],
    use_container_width=True,
    hide_index=True
)

# --------------------------------
# DOWNLOAD REPORT
# --------------------------------
csv = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Filtered Customer Data",
    data=csv,
    file_name="customer_analytics_report.csv",
    mime="text/csv"
)

st.divider()
st.caption("Customer Engagement & Product Utilization Analytics | 2026")
