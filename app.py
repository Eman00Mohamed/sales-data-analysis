import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ============================================================
# 1. PAGE CONFIGURATION & INITIAL SETUP
# ============================================================
st.set_page_config(
    page_title="Superstore Sales Performance Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for UI Enhancement
st.markdown("""
<style>
    div[data-testid="stMetric"] {
        background-color: #1E222D;
        border: 1px solid #2E3440;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }

    div[data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        border-color: #4C566A;
    }

    div[data-testid="stMetricLabel"] {
        font-size: 0.9rem !important;
        font-weight: 600 !important;
        color: #D8DEE9 !important;
    }

    div[data-testid="stMetricValue"] {
        font-size: 1.8rem !important;
        font-weight: 700 !important;
        color: #ECEFF4 !important;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0px 0px;
        padding: 10px 20px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# 2. DATA LOADING & PREPARATION (CACHED)
# ============================================================
@st.cache_data
def load_data():
    file_path = "data/Sample_Superstore.csv"
    df = pd.read_csv(file_path, encoding="latin1")
    
    # Preprocessing
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df["Ship Date"] = pd.to_datetime(df["Ship Date"])
    df["Shipping Days"] = (df["Ship Date"] - df["Order Date"]).dt.days
    df["Order Year"] = df["Order Date"].dt.year
    df["Order Month"] = df["Order Date"].dt.month
    df["Order Month Name"] = df["Order Date"].dt.month_name()
    df["Profit Margin"] = (df["Profit"] / df["Sales"]) * 100
    df["Order Value Flag"] = np.where(df["Sales"] > 500, "High", "Normal")
    
    return df

try:
    df_raw = load_data()
except Exception as e:
    st.error(f"Error loading dataset: {e}")
    st.stop()

# ============================================================
# 3. SIDEBAR FILTERS
# ============================================================
st.sidebar.header("🔍 Global Filters")

# Year Filter
years = sorted(df_raw["Order Year"].unique(), reverse=True)
selected_years = st.sidebar.multiselect("Select Year(s)", options=years, default=years)

# Region Filter
regions = df_raw["Region"].unique()
selected_regions = st.sidebar.multiselect("Select Region(s)", options=regions, default=regions)

# Category Filter
categories = df_raw["Category"].unique()
selected_categories = st.sidebar.multiselect("Select Category(s)", options=categories, default=categories)

# Segment Filter
segments = df_raw["Segment"].unique()
selected_segments = st.sidebar.multiselect("Select Segment(s)", options=segments, default=segments)

# Apply Filters
df = df_raw[
    (df_raw["Order Year"].isin(selected_years)) &
    (df_raw["Region"].isin(selected_regions)) &
    (df_raw["Category"].isin(selected_categories)) &
    (df_raw["Segment"].isin(selected_segments))
]

if df.empty:
    st.warning("⚠️ No data available for the selected filters.")
    st.stop()

# ============================================================
# 4. HEADER & KPI CARDS
# ============================================================
st.title("📊 Superstore Business Intelligence & Performance Dashboard")
st.markdown("An interactive overview of sales performance, profitability, and operational efficiency.")

# Key Metrics Calculation
total_sales = df["Sales"].sum()
total_profit = df["Profit"].sum()
overall_margin = (total_profit / total_sales) * 100 if total_sales > 0 else 0
total_orders = df["Order ID"].nunique()
avg_shipping_days = df["Shipping Days"].mean()

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Sales", f"${total_sales:,.2f}")
col2.metric("Total Profit", f"${total_profit:,.2f}")
col3.metric("Profit Margin", f"{overall_margin:.2f}%")
col4.metric("Total Orders", f"{total_orders:,}")
col5.metric("Avg Shipping Time", f"{avg_shipping_days:.1f} Days")

st.divider()
# st.markdown("<br>", unsafe_allow_html=True)

# ============================================================
# 5. TABBED DASHBOARD STRUCTURE
# ============================================================
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Sales & Profit Overview", 
    "🏷️ Category & Discount Analysis", 
    "🗺️ Regional Performance", 
    "📄 Raw Data Explorer"
])

# ------------------------------------------------------------
# TAB 1: SALES & PROFIT OVERVIEW
# ------------------------------------------------------------
with tab1:
    col_t1, col_t2 = st.columns(2)
    
    with col_t1:
        st.subheader("Monthly Sales Trend")
        monthly_trend = df.groupby(["Order Month", "Order Month Name"])["Sales"].sum().reset_index()
        monthly_trend = monthly_trend.sort_values("Order Month")
        
        fig_monthly = px.line(
            monthly_trend, 
            x="Order Month Name", 
            y="Sales", 
            markers=True,
            line_shape="spline",
            color_discrete_sequence=["#1f77b4"]
        )
        fig_monthly.update_layout(xaxis_title="Month", yaxis_title="Sales ($)")
        st.plotly_chart(fig_monthly, use_container_width=True)

    with col_t2:
        st.subheader("Yearly Sales vs. Profit")
        yearly = df.groupby("Order Year")[["Sales", "Profit"]].sum().reset_index()
        
        fig_yearly = go.Figure()
        fig_yearly.add_trace(go.Bar(x=yearly["Order Year"], y=yearly["Sales"], name="Sales", marker_color="#2ca02c"))
        fig_yearly.add_trace(go.Bar(x=yearly["Order Year"], y=yearly["Profit"], name="Profit", marker_color="#1f77b4"))
        fig_yearly.update_layout(barmode="group", xaxis_title="Year", yaxis_title="Amount ($)")
        st.plotly_chart(fig_yearly, use_container_width=True)

    st.subheader("Top 10 Sub-Categories by Sales")
    top_subcats = df.groupby("Sub-Category")[["Sales", "Profit"]].sum().reset_index()
    top_subcats = top_subcats.sort_values("Sales", ascending=False).head(10)
    
    fig_subcat = px.bar(
        top_subcats, 
        x="Sales", 
        y="Sub-Category", 
        orientation="h",
        color="Profit", 
        color_continuous_scale="Viridis",
        title="Top 10 Sub-Categories (Colored by Profitability)"
    )
    fig_subcat.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig_subcat, use_container_width=True)

# ------------------------------------------------------------
# TAB 2: CATEGORY & DISCOUNT ANALYSIS
# ------------------------------------------------------------
with tab2:
    col_c1, col_c2 = st.columns(2)
    
    with col_c1:
        st.subheader("Sales Distribution by Category")
        cat_sales = df.groupby("Category")["Sales"].sum().reset_index()
        fig_cat_pie = px.pie(cat_sales, values="Sales", names="Category", hole=0.4, color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig_cat_pie, use_container_width=True)
        
    with col_c2:
        st.subheader("Profit Distribution by Segment")
        seg_profit = df.groupby("Segment")["Profit"].sum().reset_index()
        fig_seg_bar = px.bar(seg_profit, x="Segment", y="Profit", color="Segment", color_discrete_sequence=px.colors.qualitative.Set2)
        st.plotly_chart(fig_seg_bar, use_container_width=True)

    st.subheader("Discount Impact on Profitability")
    discount_perf = df.groupby("Discount")[["Sales", "Profit"]].mean().reset_index()
    
    fig_disc = px.scatter(
        discount_perf, 
        x="Discount", 
        y="Profit", 
        size="Sales", 
        color="Profit",
        color_continuous_scale="RdYlGn",
        title="Average Profit vs. Discount Level (Bubble size represents Sales)"
    )
    fig_disc.add_hline(y=0, line_dash="dash", line_color="red", annotation_text="Breakeven Line")
    st.plotly_chart(fig_disc, use_container_width=True)

# ------------------------------------------------------------
# TAB 3: REGIONAL PERFORMANCE
# ------------------------------------------------------------
with tab3:
    col_r1, col_r2 = st.columns(2)
    
    with col_r1:
        st.subheader("Performance by Region")
        reg_perf = df.groupby("Region")[["Sales", "Profit"]].sum().reset_index()
        fig_reg = px.bar(reg_perf, x="Region", y=["Sales", "Profit"], barmode="group")
        st.plotly_chart(fig_reg, use_container_width=True)
        
    with col_r2:
        st.subheader("Top 10 States by Sales")
        state_perf = df.groupby("State")[["Sales", "Profit"]].sum().reset_index().sort_values("Sales", ascending=False).head(10)
        fig_state = px.bar(state_perf, x="State", y="Sales", color="Profit", color_continuous_scale="Tealgrn")
        st.plotly_chart(fig_state, use_container_width=True)

# ------------------------------------------------------------
# TAB 4: RAW DATA EXPLORER
# ------------------------------------------------------------
with tab4:
    st.subheader("Filtered Dataset Viewer")
    st.write(f"Showing {len(df)} records based on active filters.")
    
    st.dataframe(
        df[["Order ID", "Order Date", "Ship Date", "Category", "Sub-Category", "Region", "State", "Sales", "Profit", "Discount"]].head(20),
        use_container_width=True
    )
    
    # Download Button
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Filtered Data as CSV",
        data=csv,
        file_name="superstore_filtered_data.csv",
        mime="text/csv"
    )
