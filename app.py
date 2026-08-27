import streamlit as st
import pandas as pd


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Superstore Sales Dashboard",
    page_icon="🛒",
    layout="wide"
)


# ============================================================
# 2. LOAD DATA
# ============================================================

# Load the Superstore dataset.
df = pd.read_csv(
    "AI_journey/sales-data-analysis/data/Sample_Superstore.csv",
    encoding="latin1"
)


# ============================================================
# 3. DATA PREPARATION
# ============================================================

# Convert date columns to datetime.
df["Order Date"] = pd.to_datetime(df["Order Date"])
df["Ship Date"] = pd.to_datetime(df["Ship Date"])

# Calculate shipping duration in days.
df["Shipping Days"] = (
    df["Ship Date"] - df["Order Date"]
).dt.days

# Extract useful information from Order Date.
df["Order Year"] = df["Order Date"].dt.year
df["Order Month"] = df["Order Date"].dt.month
df["Order Month Name"] = df["Order Date"].dt.month_name()

# Calculate profit margin.
df["Profit Margin"] = (
    df["Profit"] / df["Sales"].replace(0, pd.NA)
) * 100


# ============================================================
# 4. DASHBOARD TITLE
# ============================================================

st.title("🛒 Superstore Sales Dashboard")

st.write(
    "An interactive dashboard for analyzing sales, profit, "
    "categories, regions, segments, discounts, and shipping performance."
)


# ============================================================
# 5. FILTERS
# ============================================================

st.sidebar.header("🔎 Filters")

# Category filter
categories = st.sidebar.multiselect(
    "Select Category",
    options=sorted(df["Category"].unique()),
    default=sorted(df["Category"].unique())
)

# Region filter
regions = st.sidebar.multiselect(
    "Select Region",
    options=sorted(df["Region"].unique()),
    default=sorted(df["Region"].unique())
)

# Year filter
years = st.sidebar.multiselect(
    "Select Year",
    options=sorted(df["Order Year"].unique()),
    default=sorted(df["Order Year"].unique())
)


# Apply filters
filtered_df = df[
    (df["Category"].isin(categories)) &
    (df["Region"].isin(regions)) &
    (df["Order Year"].isin(years))
]


# ============================================================
# 6. CHECK FILTER RESULTS
# ============================================================

if filtered_df.empty:

    st.warning(
        "No data matches the selected filters. "
        "Please select at least one Category, Region, and Year."
    )

    st.stop()


# ============================================================
# 7. KEY PERFORMANCE INDICATORS (KPIs)
# ============================================================

total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
average_sales = filtered_df["Sales"].mean()

profit_margin = (
    total_profit / total_sales * 100
    if total_sales != 0
    else 0
)

average_shipping_days = filtered_df["Shipping Days"].mean()


# ============================================================
# 8. KPI DISPLAY
# ============================================================

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "💰 Total Sales",
    f"${total_sales:,.2f}"
)

col2.metric(
    "📈 Total Profit",
    f"${total_profit:,.2f}"
)

col3.metric(
    "🧾 Average Sales",
    f"${average_sales:,.2f}"
)

col4.metric(
    "📊 Profit Margin",
    f"{profit_margin:.2f}%"
)

col5.metric(
    "🚚 Avg Shipping Days",
    f"{average_shipping_days:.2f}"
)


# ============================================================
# 9. SALES BY CATEGORY
# ============================================================

st.subheader("📊 Sales by Category")

category_sales = (
    filtered_df.groupby("Category")["Sales"]
    .sum()
    .sort_values(ascending=False)
)

st.bar_chart(category_sales)


# ============================================================
# 10. SALES BY REGION
# ============================================================

st.subheader("🌍 Sales by Region")

region_sales = (
    filtered_df.groupby("Region")["Sales"]
    .sum()
    .sort_values(ascending=False)
)

st.bar_chart(region_sales)


# ============================================================
# 11. SALES & PROFIT BY YEAR
# ============================================================

st.subheader("📈 Sales and Profit by Year")

yearly_analysis = (
    filtered_df.groupby("Order Year")[["Sales", "Profit"]]
    .sum()
)

st.bar_chart(yearly_analysis)


# ============================================================
# 12. PROFIT BY CATEGORY
# ============================================================

st.subheader("💰 Profit by Category")

category_profit = (
    filtered_df.groupby("Category")["Profit"]
    .sum()
    .sort_values(ascending=False)
)

st.bar_chart(category_profit)


# ============================================================
# 13. SALES BY SEGMENT
# ============================================================

st.subheader("👥 Sales by Segment")

segment_sales = (
    filtered_df.groupby("Segment")["Sales"]
    .sum()
    .sort_values(ascending=False)
)

st.bar_chart(segment_sales)


# ============================================================
# 14. MONTHLY SALES TREND
# ============================================================

st.subheader("📅 Monthly Sales Trend")

monthly_sales = (
    filtered_df.groupby("Order Month")["Sales"]
    .sum()
    .sort_index()
)

# Create a complete month index so all months are displayed.
month_names = {
    1: "January",
    2: "February",
    3: "March",
    4: "April",
    5: "May",
    6: "June",
    7: "July",
    8: "August",
    9: "September",
    10: "October",
    11: "November",
    12: "December"
}

monthly_sales.index = monthly_sales.index.map(month_names)

st.line_chart(monthly_sales)


# ============================================================
# 15. DISCOUNT VS PROFIT
# ============================================================

st.subheader("🏷️ Average Profit by Discount")

discount_profit = (
    filtered_df.groupby("Discount")["Profit"]
    .mean()
    .sort_index()
)

st.line_chart(discount_profit)


# ============================================================
# 16. TOP 5 SUB-CATEGORIES BY SALES
# ============================================================

st.subheader("🏆 Top 5 Sub-Categories by Sales")

top_subcategories = (
    filtered_df.groupby("Sub-Category")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(5)
)

st.bar_chart(top_subcategories)


# ============================================================
# 17. TOP 5 SUB-CATEGORIES BY PROFIT
# ============================================================

st.subheader("💵 Top 5 Sub-Categories by Profit")

top_profit_subcategories = (
    filtered_df.groupby("Sub-Category")["Profit"]
    .sum()
    .sort_values(ascending=False)
    .head(5)
)

st.bar_chart(top_profit_subcategories)


# ============================================================
# 18. TOP 10 STATES BY SALES
# ============================================================

st.subheader("🇺🇸 Top 10 States by Sales")

top10_states = (
    filtered_df.groupby("State")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

st.bar_chart(top10_states)


# ============================================================
# 19. STATE PROFITABILITY
# ============================================================

st.subheader("🏅 State Profitability")

state_profit = (
    filtered_df.groupby("State")["Profit"]
    .sum()
    .sort_values(ascending=False)
)

most_profitable_state = state_profit.idxmax()
most_profitable_value = state_profit.max()

least_profitable_state = state_profit.idxmin()
least_profitable_value = state_profit.min()


col1, col2 = st.columns(2)

col1.metric(
    "🥇 Most Profitable State",
    most_profitable_state,
    f"${most_profitable_value:,.2f}"
)

col2.metric(
    "⚠️ Least Profitable State",
    least_profitable_state,
    f"${least_profitable_value:,.2f}"
)


# ============================================================
# 20. DATA PREVIEW
# ============================================================

st.subheader("📋 Data Preview")

st.dataframe(
    filtered_df.head(20),
    use_container_width=True
)


# ============================================================
# 21. FOOTER
# ============================================================

st.markdown("---")

st.write(
    "Superstore Sales Analysis Dashboard | "
    "Built with Python, Pandas and Streamlit"
)