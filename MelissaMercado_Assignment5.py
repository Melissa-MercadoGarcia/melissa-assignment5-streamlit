# Assignment 5 – Streamlit Web Application
# This app loads the Juice & Smoothie dataset and generates:
# 1. Category Sales Comparison (Bar Chart)
# 2. Daily Sales Trend (Line Chart)
# 3. Satisfaction Rating Distribution (Bar Chart)
# Tabs are used to organize the charts (Bonus).

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# ---------------- PAGE SETUP ----------------
st.set_page_config(page_title="Juice & Smoothie Sales Dashboard", layout="wide")
st.title("Juice & Smoothie Sales Dashboard")

st.write(
    "Upload the provided juice sales dataset to explore category sales, "
    "daily sales trends, and customer satisfaction ratings."
)

# ---------------- FILE UPLOADER ----------------
uploaded_file = st.file_uploader(
    "Upload your dataset (CSV or Excel)", 
    type=["csv", "xlsx"]
)

if uploaded_file is None:
    st.info("👆 Please upload your juice sales dataset to continue.")
    st.stop()

# ---------------- READ DATASET ----------------
if uploaded_file.name.lower().endswith(".csv"):
    df = pd.read_csv(uploaded_file)
else:
    df = pd.read_excel(uploaded_file)

# Show preview of first and last 5 rows
st.subheader("Dataset Preview")
st.write("First 5 rows:")
st.dataframe(df.head())

st.write("Last 5 rows:")
st.dataframe(df.tail())

# ---------------- HELPER: FIND COLUMN NAMES ----------------
def find_column(possible_names):
    """
    Searches for a matching column name regardless of formatting differences.
    Helps avoid errors if the dataset labels are slightly different.
    """
    lower_map = {col.strip().lower(): col for col in df.columns}
    for name in possible_names:
        if name.lower() in lower_map:
            return lower_map[name.lower()]
    return None

# Identify key columns
category_col = find_column(["Category"])
sales_col = find_column(["$ Sales", "Sales", "Total Sales", "Sales ($)"])
date_col = find_column(["Date Ordered", "Order Date", "Date"])
satisfaction_col = find_column(["Service Satisfaction Rating", "Satisfaction Rating"])

# Missing column check
missing = []
if category_col is None: missing.append("Category")
if sales_col is None: missing.append("$ Sales")
if date_col is None: missing.append("Date Ordered")
if satisfaction_col is None: missing.append("Service Satisfaction Rating")

if missing:
    st.error("Missing required column(s): " + ", ".join(missing))
    st.write("Columns found:", list(df.columns))
    st.stop()

# Convert date column to proper datetime format
df[date_col] = pd.to_datetime(df[date_col], errors="coerce")

# ---------------- TABS ----------------
tab1, tab2, tab3 = st.tabs(["Category Sales", "Sales Over Time", "Satisfaction Ratings"])

# ================================================================
# TAB 1 — CATEGORY SALES (BAR CHART)
# ================================================================
with tab1:
    st.header("Question 1: Category Sales Comparison (Juices vs Smoothies)")

    category_sales = df.groupby(category_col)[sales_col].sum().sort_values(ascending=False)

    st.write("### Total Sales by Category")
    st.dataframe(category_sales.reset_index())

    fig1, ax1 = plt.subplots()
    ax1.bar(category_sales.index, category_sales.values)
    ax1.set_title("Total Sales by Category")
    ax1.set_xlabel("Category")
    ax1.set_ylabel("Total Sales ($)")
    st.pyplot(fig1)

    st.write(
        "**Interpretation Tip:** The taller bar shows which category earned more revenue."
    )

# ================================================================
# TAB 2 — DAILY SALES TREND (LINE CHART)
# ================================================================
with tab2:
    st.header("Question 2: Daily Sales Trend")

    df_dates = df.dropna(subset=[date_col])
    daily_sales = df_dates.groupby(date_col)[sales_col].sum().sort_index()

    st.write("### Total Sales by Date")
    st.dataframe(daily_sales.reset_index())

    fig2, ax2 = plt.subplots()
    ax2.plot(daily_sales.index, daily_sales.values)
    ax2.set_title("Daily Sales Over Time")
    ax2.set_xlabel("Date")
    ax2.set_ylabel("Total Sales ($)")
    plt.xticks(rotation=45)
    fig2.tight_layout()
    st.pyplot(fig2)

    st.write(
        "**Interpretation Tip:** Look for peaks or dips and describe if sales trend upward, "
        "downward, or fluctuate."
    )

# ================================================================
# TAB 3 — SATISFACTION RATING (BAR DISTRIBUTION)
# ================================================================
with tab3:
    st.header("Question 3: Satisfaction Rating Distribution")

    ratings = df[satisfaction_col].dropna()
    rating_counts = ratings.value_counts().sort_index()

    st.write("### Rating Counts")
    st.dataframe(
        rating_counts.reset_index().rename(columns={"index": "Rating", satisfaction_col: "Count"})
    )

    fig3, ax3 = plt.subplots()
    ax3.bar(rating_counts.index.astype(str), rating_counts.values)
    ax3.set_title("Service Satisfaction Rating Distribution")
    ax3.set_xlabel("Rating (1–5)")
    ax3.set_ylabel("Number of Customers")
    st.pyplot(fig3)

    st.write(
        "**Interpretation Tip:** The highest bar represents the most common satisfaction level."
    )
