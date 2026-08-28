import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


# ============================================================
# 1. PAGE CONFIGURATION & CUSTOM STYLING
# ============================================================

st.set_page_config(
    page_title="Superstore Intelligence Dashboard",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom styling for metric cards and dashboard layout.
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
# 2. LOAD & PREPARE DATA
# ============================================================

@st.cache_data
def load_data():

    # Load dataset from the repository.
    df = pd.read_csv(
        "AI_journey/sales-data-analysis/data/Sample_Superstore.csv",
        encoding="latin1"
    )

    # Convert date columns.
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df["Ship Date"] = pd.to_datetime(df["Ship Date"])

    # Calculate shipping duration.
    df["Shipping Days"] = (
        df["Ship Date"] - df["Order Date"]
    ).dt.days

    # Extract time information.
    df["Order Year"] = df["Order Date"].dt.year
    df["Order Month"] = df["Order Date"].dt.month

    # Create Year-Month for time-series analysis.
    df["Year-Month"] = (
        df["Order Date"]
        .dt.to_period("M")
        .astype(str)
    )

    return df


# Load dataset safely.
try:
    df = load_data()

except Exception as e:
    st.error(
        f"⚠️ Unable to load dataset. "
        f"Please verify the file path. Error: {e}"
    )
    st.stop()


# ============================================================
# 3. SIDEBAR FILTERS
# ============================================================

st.sidebar.title("🛍️ Superstore Hub")
st.sidebar.markdown("---")
st.sidebar.header("🔎 Global Filters")


# Date range filter
min_date = df["Order Date"].min().date()
max_date = df["Order Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)


# Region filter
regions = st.sidebar.multiselect(
    "Region",
    options=sorted(df["Region"].unique()),
    default=sorted(df["Region"].unique())
)


# Category filter
categories = st.sidebar.multiselect(
    "Category",
    options=sorted(df["Category"].unique()),
    default=sorted(df["Category"].unique())
)


# Segment filter
segments = st.sidebar.multiselect(
    "Customer Segment",
    options=sorted(df["Segment"].unique()),
    default=sorted(df["Segment"].unique())
)


# Convert selected dates to datetime.
if len(date_range) == 2:

    start_date = pd.to_datetime(date_range[0])
    end_date = pd.to_datetime(date_range[1])

else:

    start_date = pd.to_datetime(min_date)
    end_date = pd.to_datetime(max_date)


# Apply filters.
filtered_df = df[
    (df["Order Date"] >= start_date) &
    (df["Order Date"] <= end_date) &
    (df["Category"].isin(categories)) &
    (df["Region"].isin(regions)) &
    (df["Segment"].isin(segments))
]


# Stop if no data matches the filters.
if filtered_df.empty:

    st.warning(
        "⚠️ No data matches your active filter criteria. "
        "Please adjust the sidebar filters."
    )

    st.stop()


# Sidebar summary.
st.sidebar.markdown("---")

st.sidebar.caption(
    f"📦 **{len(filtered_df):,}** Transactions Selected"
)

st.sidebar.caption(
    f"📍 **{filtered_df['State'].nunique()}** Unique States"
)


# ============================================================
# 4. DASHBOARD HEADER & KPIs
# ============================================================

st.title("🛒 Executive Sales & Profit Analytics")

st.markdown(
    "Monitor performance, trace profitability leaks, "
    "and uncover geographic trends across store operations."
)


# KPI calculations.
total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
total_orders = filtered_df["Order ID"].nunique()

profit_margin = (
    total_profit / total_sales * 100
    if total_sales > 0
    else 0
)

avg_shipping_days = filtered_df["Shipping Days"].mean()


# KPI cards.
kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)

kpi1.metric(
    "💰 Total Revenue",
    f"${total_sales:,.0f}"
)

kpi2.metric(
    "📈 Net Profit",
    f"${total_profit:,.0f}"
)

kpi3.metric(
    "🛒 Total Orders",
    f"{total_orders:,}"
)

kpi4.metric(
    "📊 Profit Margin",
    f"{profit_margin:.1f}%"
)

kpi5.metric(
    "🚚 Avg Ship Time",
    f"{avg_shipping_days:.1f} Days"
)

st.markdown("<br>", unsafe_allow_html=True)


# ============================================================
# 5. TABBED DASHBOARD
# ============================================================

tab_overview, tab_products, tab_geo, tab_data = st.tabs([
    "📈 Performance Overview",
    "📦 Products & Pricing Insights",
    "🗺️ Regional & State Analytics",
    "📋 Raw Dataset Explorer"
])


# ============================================================
# TAB 1: PERFORMANCE OVERVIEW
# ============================================================

with tab_overview:

    col_trend, col_segment = st.columns([2, 1])

    # --------------------------------------------------------
    # Monthly Sales & Profit
    # --------------------------------------------------------

    with col_trend:

        st.subheader("Monthly Sales & Profit Trajectory")

        monthly_df = (
            filtered_df
            .groupby("Year-Month")[["Sales", "Profit"]]
            .sum()
            .reset_index()
        )

        fig_trend = go.Figure()

        fig_trend.add_trace(
            go.Scatter(
                x=monthly_df["Year-Month"],
                y=monthly_df["Sales"],
                mode="lines+markers",
                name="Sales",
                line=dict(
                    color="#00B4D8",
                    width=3
                ),
                fill="tozeroy",
                fillcolor="rgba(0, 180, 216, 0.08)"
            )
        )

        fig_trend.add_trace(
            go.Scatter(
                x=monthly_df["Year-Month"],
                y=monthly_df["Profit"],
                mode="lines+markers",
                name="Profit",
                line=dict(
                    color="#2ECC71",
                    width=2,
                    dash="dash"
                )
            )
        )

        fig_trend.update_layout(
            height=380,
            margin=dict(
                l=20,
                r=20,
                t=30,
                b=20
            ),
            hovermode="x unified",
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            ),
            template="plotly_dark"
        )

        st.plotly_chart(
            fig_trend,
            use_container_width=True
        )


    # --------------------------------------------------------
    # Sales Share by Segment
    # --------------------------------------------------------

    with col_segment:

        st.subheader("Sales Share by Segment")

        segment_df = (
            filtered_df
            .groupby("Segment")["Sales"]
            .sum()
            .reset_index()
        )

        fig_segment = px.pie(
            segment_df,
            values="Sales",
            names="Segment",
            hole=0.55,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )

        fig_segment.update_traces(
            textposition="inside",
            textinfo="percent+label"
        )

        fig_segment.update_layout(
            height=380,
            showlegend=False,
            margin=dict(
                l=20,
                r=20,
                t=30,
                b=20
            ),
            template="plotly_dark"
        )

        st.plotly_chart(
            fig_segment,
            use_container_width=True
        )


    st.markdown("---")


    # --------------------------------------------------------
    # Category Sales vs Profit
    # --------------------------------------------------------

    col_cat, col_year = st.columns(2)

    with col_cat:

        st.subheader("Category Sales vs. Profit Performance")

        cat_df = (
            filtered_df
            .groupby("Category")[["Sales", "Profit"]]
            .sum()
            .reset_index()
        )

        fig_cat = px.bar(
            cat_df,
            x="Category",
            y=["Sales", "Profit"],
            barmode="group",
            color_discrete_map={
                "Sales": "#3498DB",
                "Profit": "#2ECC71"
            }
        )

        fig_cat.update_layout(
            height=320,
            template="plotly_dark",
            margin=dict(
                l=20,
                r=20,
                t=30,
                b=20
            )
        )

        st.plotly_chart(
            fig_cat,
            use_container_width=True
        )


    # --------------------------------------------------------
    # Annual Sales by Category
    # --------------------------------------------------------

    with col_year:

        st.subheader("Annual Sales by Category")

        yearly_df = (
            filtered_df
            .groupby(
                ["Order Year", "Category"]
            )["Sales"]
            .sum()
            .reset_index()
        )

        fig_year = px.bar(
            yearly_df,
            x="Order Year",
            y="Sales",
            color="Category",
            color_discrete_sequence=px.colors.qualitative.Safe
        )

        fig_year.update_layout(
            height=320,
            template="plotly_dark",
            margin=dict(
                l=20,
                r=20,
                t=30,
                b=20
            )
        )

        st.plotly_chart(
            fig_year,
            use_container_width=True
        )


# ============================================================
# TAB 2: PRODUCTS & PRICING INSIGHTS
# ============================================================

with tab_products:

    col_sub_sales, col_sub_profit = st.columns(2)


    # --------------------------------------------------------
    # Top Sub-Categories by Sales
    # --------------------------------------------------------

    with col_sub_sales:

        st.subheader("Top 8 Sub-Categories by Revenue")

        top_sub_sales = (
            filtered_df
            .groupby("Sub-Category")["Sales"]
            .sum()
            .nlargest(8)
            .reset_index()
        )

        fig_sub_sales = px.bar(
            top_sub_sales,
            y="Sub-Category",
            x="Sales",
            orientation="h",
            color="Sales",
            color_continuous_scale="Viridis",
            text_auto=".2s"
        )

        fig_sub_sales.update_layout(
            height=380,
            yaxis=dict(autorange="reversed"),
            template="plotly_dark",
            margin=dict(
                l=20,
                r=20,
                t=30,
                b=20
            )
        )

        st.plotly_chart(
            fig_sub_sales,
            use_container_width=True
        )


    # --------------------------------------------------------
    # Top Sub-Categories by Profit
    # --------------------------------------------------------

    with col_sub_profit:

        st.subheader("Top 8 Sub-Categories by Profitability")

        top_sub_profit = (
            filtered_df
            .groupby("Sub-Category")["Profit"]
            .sum()
            .nlargest(8)
            .reset_index()
        )

        fig_sub_profit = px.bar(
            top_sub_profit,
            y="Sub-Category",
            x="Profit",
            orientation="h",
            color="Profit",
            color_continuous_scale="Greens",
            text_auto=".2s"
        )

        fig_sub_profit.update_layout(
            height=380,
            yaxis=dict(autorange="reversed"),
            template="plotly_dark",
            margin=dict(
                l=20,
                r=20,
                t=30,
                b=20
            )
        )

        st.plotly_chart(
            fig_sub_profit,
            use_container_width=True
        )


    st.markdown("---")


    # --------------------------------------------------------
    # Discount Impact
    # --------------------------------------------------------

    st.subheader("🏷️ Discount Impact on Profitability")

    st.caption(
        "High discount rates can reduce profitability "
        "and turn orders into losses."
    )

    discount_df = (
        filtered_df
        .groupby("Discount")
        .agg(
            Average_Profit=("Profit", "mean"),
            Total_Orders=("Order ID", "count")
        )
        .reset_index()
    )

    fig_discount = px.scatter(
        discount_df,
        x="Discount",
        y="Average_Profit",
        size="Total_Orders",
        color="Average_Profit",
        color_continuous_scale="RdYlGn",
        labels={
            "Average_Profit": "Avg Profit ($)",
            "Discount": "Discount Rate"
        },
        hover_data=["Total_Orders"]
    )

    fig_discount.add_hline(
        y=0,
        line_dash="dash",
        line_color="#E74C3C"
    )

    fig_discount.update_layout(
        height=350,
        template="plotly_dark",
        margin=dict(
            l=20,
            r=20,
            t=30,
            b=20
        )
    )

    st.plotly_chart(
        fig_discount,
        use_container_width=True
    )


# ============================================================
# TAB 3: REGIONAL & STATE ANALYTICS
# ============================================================

with tab_geo:

    st.subheader("🗺️ State Profitability Analysis")

    state_df = (
        filtered_df
        .groupby("State")
        .agg(
            Total_Sales=("Sales", "sum"),
            Total_Profit=("Profit", "sum")
        )
        .reset_index()
    )


    # Find most and least profitable states.
    top_state = state_df.loc[
        state_df["Total_Profit"].idxmax()
    ]

    worst_state = state_df.loc[
        state_df["Total_Profit"].idxmin()
    ]


    # Display state highlights.
    m1, m2 = st.columns(2)

    m1.info(
        f"🥇 **Most Profitable State:** "
        f"{top_state['State']} "
        f"(+${top_state['Total_Profit']:,.2f})"
    )

    m2.error(
        f"⚠️ **Least Profitable State:** "
        f"{worst_state['State']} "
        f"(${worst_state['Total_Profit']:,.2f})"
    )


    # Top 15 states by profit.
    fig_state = px.bar(
        state_df
        .sort_values(
            by="Total_Profit",
            ascending=False
        )
        .head(15),
        x="State",
        y="Total_Profit",
        color="Total_Profit",
        color_continuous_scale="Tealgrn",
        text_auto=".2s",
        title="Top 15 States by Total Profit"
    )

    fig_state.update_layout(
        height=400,
        template="plotly_dark",
        margin=dict(
            l=20,
            r=20,
            t=40,
            b=20
        )
    )

    st.plotly_chart(
        fig_state,
        use_container_width=True
    )


# ============================================================
# TAB 4: DATA EXPLORER & DOWNLOADS
# ============================================================

with tab_data:

    st.subheader("📋 Active Filter Data Preview")

    st.caption(
        "Inspect filtered records and download "
        "the selected dataset for offline reporting."
    )


    # Search customers or products.
    search_query = st.text_input(
        "🔍 Quick Search Product or Customer",
        ""
    )


    display_df = filtered_df


    if search_query:

        display_df = filtered_df[
            filtered_df["Customer Name"]
            .str.contains(
                search_query,
                case=False,
                na=False
            )
            |
            filtered_df["Product Name"]
            .str.contains(
                search_query,
                case=False,
                na=False
            )
        ]


    # Display selected columns.
    st.dataframe(
        display_df[
            [
                "Order ID",
                "Order Date",
                "Customer Name",
                "Region",
                "State",
                "Category",
                "Sub-Category",
                "Sales",
                "Profit",
                "Discount"
            ]
        ],
        use_container_width=True,
        height=400
    )


    # Download filtered data.
    csv_data = filtered_df.to_csv(
        index=False
    ).encode("utf-8")


    st.download_button(
        label="📥 Download Filtered Data CSV",
        data=csv_data,
        file_name="filtered_superstore_data.csv",
        mime="text/csv"
    )


# ============================================================
# 6. FOOTER
# ============================================================

st.markdown("---")

st.caption(
    "🚀 Superstore Business Intelligence Console | "
    "Powered by Streamlit & Plotly"
)
