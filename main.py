# ============================================================
# 1. IMPORT LIBRARIES
# ============================================================

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# ============================================================
# 2. LOAD DATA
# ============================================================

# Read the Superstore dataset from the CSV file.
# "latin1" is used because the dataset may contain special characters.
df = pd.read_csv("AI_journey/sales-data-analysis/data/Sample_Superstore.csv", encoding="latin1")

# ============================================================
# 3. DATA INSPECTION
# ============================================================

# Quick look at the dataset structure and contents.
# Uncomment these lines when you need to inspect the raw data.

print(df.head())          # First 5 rows
print(df.tail())          # Last 5 rows
print(df.shape)           # Number of rows and columns
print(df.columns)         # Column names
print(df.dtypes)          # Data type of each column
print(df.info())          # Data types + non-null values
print(df.describe())      # Summary statistics

# Check for missing values and duplicated rows.
print(df.isnull().sum())
print(df.duplicated().sum())

# سجدة شكر مفيش Missing Values ولا Duplicates 


# ============================================================
# 4. DATA CLEANING & PREPARATION
# ============================================================

# Convert date columns from strings to datetime objects.
# This allows us to perform date calculations and extract
# information such as year and month.
df["Order Date"] = pd.to_datetime(df["Order Date"])
df["Ship Date"] = pd.to_datetime(df["Ship Date"])


# Calculate the number of days between the order date
# and the shipping date.
# .dt.days extracts the number of days from the time difference.
df["Shipping Days"] = (df["Ship Date"] - df["Order Date"]).dt.days


# Check whether important numerical columns contain
# unrealistic or invalid values.

print(df[["Sales", "Quantity", "Discount", "Profit", "Shipping Days"]].describe())

print("Negative Sales:", (df["Sales"] < 0).sum())
print("Invalid Quantity:", (df["Quantity"] <= 0).sum())
print("Invalid Discount:",((df["Discount"] < 0) | (df["Discount"] > 1)).sum())
print("Negative Shipping Days:", (df["Shipping Days"] < 0).sum())

# Sales values of 0 would break the Profit Margin calculation below
# (division by zero), so it's worth checking for them explicitly.
print("Zero Sales rows:", (df["Sales"] == 0).sum())

# ============================================================
# 5. FEATURE ENGINEERING
# ============================================================

# Extract useful information from Order Date.
# These new columns will make time-based analysis easier.

df["Order Year"] = df["Order Date"].dt.year
df["Order Month"] = df["Order Date"].dt.month
df["Order Month Name"] = df["Order Date"].dt.month_name()


# Calculate Profit Margin:
# Profit Margin = (Profit / Sales) * 100
# It shows the percentage of sales that becomes profit.
df["Profit Margin"] = (df["Profit"] / df["Sales"]) * 100

# Flag high-value orders using NumPy's vectorized where().
# This runs on the whole column at once instead of looping row by row.
sales_array = df["Sales"].values  # Pandas column -> NumPy array
df["Order Value Flag"] = np.where(sales_array > 500, "High", "Normal")

# ============================================================
# 6. BASIC BUSINESS OVERVIEW
# ============================================================

# Calculate total Sales and total Profit.
total_sales = df["Sales"].sum()
total_profit = df["Profit"].sum()

print("\n===== BUSINESS OVERVIEW =====")
print("Total Sales:", total_sales)
print("Total Profit:", total_profit)


# Average, spread and range using NumPy statistical functions directly
# on the underlying array (rather than the Pandas .mean()/.std() wrappers).
print("Average Sales (np.mean):", np.mean(sales_array))
print("Sales Std Dev (np.std):", np.std(sales_array))
print("Highest Sale (np.max):", np.max(sales_array))
print("Lowest Sale (np.min):", np.min(sales_array))
 
profit_array = df["Profit"].values
print("Average Profit (np.mean):", np.mean(profit_array))
print("Highest Profit (np.max):", np.max(profit_array))
print("Lowest Profit (np.min):", np.min(profit_array))
 
print(f"Insight: High-value orders (Sales > 500) make up "
      f"{(df['Order Value Flag'] == 'High').sum()} of {len(df)} total orders.")

# ============================================================
# 7. EXPLORATORY DATA ANALYSIS (EDA)
# ============================================================

# ------------------------------------------------------------
# 7.1 Sales & Profit by Category
# ------------------------------------------------------------

category_analysis = (df.groupby("Category")[["Sales", "Profit"]].sum().sort_values("Sales", ascending=False))

print("\n===== SALES & PROFIT BY CATEGORY =====")
print(category_analysis)
print(f"Insight: {category_analysis['Sales'].idxmax()} leads all categories in "
      f"total sales (${category_analysis['Sales'].max():,.2f}).")

# ------------------------------------------------------------
# 7.2 Sales & Profit by Sub-Category
# ------------------------------------------------------------

subcategory_analysis = (
    df.groupby("Sub-Category")[["Sales", "Profit"]]
    .sum()
    .sort_values("Sales", ascending=False)
)

print("\n===== SALES & PROFIT BY SUB-CATEGORY =====")
print(subcategory_analysis)


# ------------------------------------------------------------
# 7.3 Sales & Profit by Region
# ------------------------------------------------------------

region_analysis = (
    df.groupby("Region")[["Sales", "Profit"]]
    .sum()
    .sort_values("Sales", ascending=False)
)

print("\n===== SALES & PROFIT BY REGION =====")
print(region_analysis)
print(f"Insight: The {region_analysis['Sales'].idxmax()} region generates the "
      f"most sales, while {region_analysis['Sales'].idxmin()} generates the least.")


# ------------------------------------------------------------
# 7.4 Top 10 States by Sales
# ------------------------------------------------------------

state_analysis = (
    df.groupby("State")[["Sales", "Profit"]]
    .sum()
    .sort_values("Sales", ascending=False)
    .head(10)
)

print("\n===== TOP 10 STATES BY SALES =====")
print(state_analysis)


# ------------------------------------------------------------
# 7.5 Sales & Profit by Segment
# ------------------------------------------------------------

segment_analysis = (
    df.groupby("Segment")[["Sales", "Profit"]]
    .sum()
    .sort_values("Sales", ascending=False)
)

print("\n===== SALES & PROFIT BY SEGMENT =====")
print(segment_analysis)


# ------------------------------------------------------------
# 7.6 Discount Analysis
# ------------------------------------------------------------

# Calculate average Sales and Profit for each discount level.
discount_analysis = (
    df.groupby("Discount")[["Sales", "Profit"]]
    .mean()
    .sort_index()
)

print("\n===== DISCOUNT ANALYSIS =====")
print(discount_analysis)
print(f"Insight: Average profit tends to fall as discount increases, "
      f"turning negative at higher discount levels — deep discounts are "
      f"eating into profit.")


# ============================================================
# 8. TIME-BASED ANALYSIS
# ============================================================

# Sales and Profit by year.
yearly_analysis = (
    df.groupby("Order Year")[["Sales", "Profit"]]
    .sum()
)

print("\n===== SALES & PROFIT BY YEAR =====")
print(yearly_analysis)


# Sales by month.
monthly_sales = (
    df.groupby("Order Month")["Sales"]
    .sum()
    .sort_index()
)

print("\n===== MONTHLY SALES =====")
print(monthly_sales)

print(f"Insight: Sales peak in month {monthly_sales.idxmax()} and are lowest "
      f"in month {monthly_sales.idxmin()}, suggesting a seasonal pattern.")

# ============================================================
# 9. KEY INSIGHTS
# ============================================================

# Top 5 Sub-Categories by Sales.
top_subcategories = (
    df.groupby("Sub-Category")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(5)
)

print("\n===== TOP 5 SUB-CATEGORIES BY SALES =====")
print(top_subcategories)


# Top 5 Sub-Categories by Profit.
top_profit_subcategories = (
    df.groupby("Sub-Category")["Profit"]
    .sum()
    .sort_values(ascending=False)
    .head(5)
)

print("\n===== TOP 5 SUB-CATEGORIES BY PROFIT =====")
print(top_profit_subcategories)
print(f"Insight: {top_subcategories.idxmax()} is the top-selling sub-category, "
      f"but the most profitable sub-category is {top_profit_subcategories.idxmax()} "
      f"— the two aren't the same.")



# Find the most and least profitable states.
state_profit = df.groupby("State")["Profit"].sum()

print("\n===== STATE PROFITABILITY =====")
print("Most Profitable State:", state_profit.idxmax(), state_profit.max())
print("Least Profitable State:", state_profit.idxmin(), state_profit.min())
print(f"Insight: {state_profit.idxmax()} is the most profitable state "
      f"(${state_profit.max():,.2f}), while {state_profit.idxmin()} is the least "
      f"profitable (${state_profit.min():,.2f}).")


# Find the Category with the highest Sales and highest Profit.
print("\n===== CATEGORY PERFORMANCE =====")

print("Highest Sales Category:", category_analysis["Sales"].idxmax())
print("Highest Profit Category:", category_analysis["Profit"].idxmax())


# ============================================================
# 10. DATA VISUALIZATION
# ============================================================

# ------------------------------------------------------------
# 10.1 Total Sales by Category
# ------------------------------------------------------------

category_sales = category_analysis["Sales"]

plt.figure(figsize=(8, 5))
plt.bar(category_sales.index, category_sales.values)

plt.title("Total Sales by Category")
plt.xlabel("Category")
plt.ylabel("Sales")
plt.savefig(f"AI_journey/sales-data-analysis/visualizations/sales_by_category.png", dpi=150)
plt.show()


# ------------------------------------------------------------
# 10.2 Total Sales by Region
# ------------------------------------------------------------

region_sales = region_analysis["Sales"]

plt.figure(figsize=(8, 5))
plt.bar(region_sales.index, region_sales.values)

plt.title("Total Sales by Region")
plt.xlabel("Region")
plt.ylabel("Sales")
plt.savefig(f"AI_journey/sales-data-analysis/visualizations/sales_by_region.png", dpi=150)
plt.show()


# ------------------------------------------------------------
# 10.3 Sales & Profit by Year
# ------------------------------------------------------------

yearly_analysis.plot(
    kind="bar",
    figsize=(8, 5)
)

plt.title("Sales and Profit by Year")
plt.xlabel("Year")
plt.ylabel("Amount")
plt.xticks(rotation=0)
plt.savefig(f"AI_journey/sales-data-analysis/visualizations/sales_profit_by_year.png", dpi=150)
plt.show()


# ------------------------------------------------------------
# 10.4 Total Profit by Category
# ------------------------------------------------------------

category_profit = category_analysis["Profit"]

plt.figure(figsize=(8, 5))
plt.bar(category_profit.index, category_profit.values)

plt.title("Total Profit by Category")
plt.xlabel("Category")
plt.ylabel("Profit")
plt.savefig(f"AI_journey/sales-data-analysis/visualizations/profit_by_category.png", dpi=150)
plt.show()


# ------------------------------------------------------------
# 10.5 Average Profit by Discount
# ------------------------------------------------------------

discount_profit = (
    df.groupby("Discount")["Profit"]
    .mean()
    .sort_index()
)

plt.figure(figsize=(8, 5))
plt.plot(
    discount_profit.index,
    discount_profit.values,
    marker="o"
)

plt.title("Average Profit by Discount")
plt.xlabel("Discount")
plt.ylabel("Average Profit")
plt.savefig(f"AI_journey/sales-data-analysis/visualizations/avg_profit_by_discount.png", dpi=150)
plt.show()


# ------------------------------------------------------------
# 10.6 Total Sales by Segment
# ------------------------------------------------------------

segment_sales = segment_analysis["Sales"]

plt.figure(figsize=(8, 5))
plt.bar(segment_sales.index, segment_sales.values)

plt.title("Total Sales by Segment")
plt.xlabel("Segment")
plt.ylabel("Sales")
plt.savefig(f"AI_journey/sales-data-analysis/visualizations/sales_by_segment.png", dpi=150)
plt.show()


# ------------------------------------------------------------
# 10.7 Monthly Sales Trend
# ------------------------------------------------------------

plt.figure(figsize=(8, 5))
plt.plot(
    monthly_sales.index,
    monthly_sales.values,
    marker="o"
)

plt.title("Monthly Sales Trend")
plt.xlabel("Month")
plt.ylabel("Sales")
plt.xticks(range(1, 13))
plt.savefig(f"AI_journey/sales-data-analysis/visualizations/monthly_sales_trend.png", dpi=150)
plt.show()



# ------------------------------------------------------------
# 10.8 Top 10 Sub-Categories by Sales
# ------------------------------------------------------------
 
top10_subcategories = (
    df.groupby("Sub-Category")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)
 
plt.figure(figsize=(8, 5))
plt.bar(top10_subcategories.index, top10_subcategories.values)
plt.title("Top 10 Sub-Categories by Sales")
plt.xlabel("Sub-Category")
plt.ylabel("Sales")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(f"AI_journey/sales-data-analysis/visualizations/top10_subcategories.png", dpi=150)
plt.show()