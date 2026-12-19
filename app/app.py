"""Online retail sales dashboard.

Devixo Solutions AI/ML Internship Program, Task 01: Python Programming,
Data Analysis & Visualization.

Run from the project root:
    streamlit run app/app.py

The app reads the cleaned dataset exported by the notebook
(dataset/cleaned_data.csv.gz), so it always matches the analysis.
"""

import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from matplotlib.ticker import FuncFormatter, MaxNLocator

st.set_page_config(page_title="Online retail dashboard", layout="wide")

DATA_PATH = Path(__file__).resolve().parent.parent / "dataset" / "cleaned_data.csv.gz"
NON_COUNTRY = ["Unspecified", "European Community"]
NUM_COLS = ["Quantity", "Unit_Price", "Total_Price"]
DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

COLUMN_INFO = {
    "Invoice_Number": "Invoice identifier; one invoice can have many lines",
    "Product_Code": "Product identifier",
    "Product_Description": "Product name",
    "Quantity": "Units sold on this order line",
    "Invoice_Date": "Date and time of the invoice",
    "Unit_Price": "Price per unit",
    "Customer_ID": "Customer identifier ('Unknown' when not recorded)",
    "Country": "Customer's country",
    "Total_Price": "Quantity x Unit_Price (revenue of the line)",
}
BASE_COLS = list(COLUMN_INFO)
PARTIAL_MONTH = pd.Timestamp("2011-12-01")  # the data ends on 9 December 2011


def hbar(series: pd.Series, xlabel: str, ylabel: str):
    """Horizontal bar chart with the largest value at the top and full labels."""
    labels = [textwrap.shorten(str(name), width=36, placeholder="...") for name in series.index]
    fig, ax = plt.subplots(figsize=(6.5, max(3.0, 0.4 * len(series) + 1.2)))
    ax.barh(labels[::-1], series.to_numpy()[::-1], color="steelblue")
    ax.xaxis.set_major_locator(MaxNLocator(nbins=5))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.tick_params(axis="y", labelsize=8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    return fig


@st.cache_data(show_spinner="Loading data...")
def load_data() -> pd.DataFrame:
    df = pd.read_csv(
        DATA_PATH,
        parse_dates=["Invoice_Date"],
        dtype={"Invoice_Number": str, "Product_Code": str, "Customer_ID": str},
    )
    df["Weekday"] = df["Invoice_Date"].dt.day_name()
    df["Month"] = df["Invoice_Date"].dt.to_period("M").dt.to_timestamp()
    return df


if not DATA_PATH.exists():
    st.error(
        f"Cleaned dataset not found at {DATA_PATH}. "
        "Run the export cell at the end of Part 3 in the notebook first."
    )
    st.stop()

df = load_data()

# ---------------------------------------------------------------- filters
st.sidebar.header("Filters")

min_date = df["Invoice_Date"].min().date()
max_date = df["Invoice_Date"].max().date()
date_range = st.sidebar.date_input(
    "Invoice date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)
if not isinstance(date_range, (tuple, list)) or len(date_range) != 2:
    st.info("Pick both a start date and an end date in the sidebar.")
    st.stop()
start, end = date_range

selected_countries = st.sidebar.multiselect(
    "Countries (leave empty for all)", sorted(df["Country"].unique())
)
include_unknown = st.sidebar.checkbox(
    "Include sales with no customer ID",
    value=True,
    help="About a quarter of the raw rows have no customer ID. "
    "They are valid sales, so they are included by default.",
)

mask = (df["Invoice_Date"] >= pd.Timestamp(start)) & (
    df["Invoice_Date"] < pd.Timestamp(end) + pd.Timedelta(days=1)
)
if selected_countries:
    mask &= df["Country"].isin(selected_countries)
if not include_unknown:
    mask &= df["Customer_ID"] != "Unknown"
fdf = df[mask]

if fdf.empty:
    st.warning("No transactions match these filters. Widen the date range or clear the country filter.")
    st.stop()

# ---------------------------------------------------------------- header + KPIs
st.title("Online retail sales dashboard")
st.caption(
    "Transactions of a UK-based online retailer, 1 Dec 2010 to 9 Dec 2011 "
    "(Kaggle: Online Retail / E-Commerce Data). Figures are gross sales after cleaning; "
    "cancelled invoices are excluded. Currency is not stated in the data."
)

revenue = fdf["Total_Price"].sum()
invoices = fdf["Invoice_Number"].nunique()
known_customers = fdf.loc[fdf["Customer_ID"] != "Unknown", "Customer_ID"].nunique()

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Revenue", f"{revenue:,.0f}")
k2.metric("Order lines", f"{len(fdf):,}")
k3.metric("Invoices", f"{invoices:,}")
k4.metric("Units sold", f"{fdf['Quantity'].sum():,}")
k5.metric("Identified customers", f"{known_customers:,}")
k6.metric("Revenue per invoice", f"{revenue / invoices:,.0f}")

tab_overview, tab_time, tab_rank, tab_stats, tab_insights = st.tabs(
    ["Overview", "Sales over time", "Products, countries and customers",
     "Statistics and correlation", "Key insights"]
)

# ---------------------------------------------------------------- overview
with tab_overview:
    o1, o2, o3 = st.columns(3)
    o1.metric("Total records (full cleaned dataset)", f"{len(df):,}")
    o2.metric("Total columns", len(BASE_COLS))
    o3.metric("Records in current selection", f"{len(fdf):,}")

    st.subheader("Columns")
    st.dataframe(
        pd.DataFrame(
            {
                "Column": BASE_COLS,
                "Type": [str(df[c].dtype) for c in BASE_COLS],
                "Description": [COLUMN_INFO[c] for c in BASE_COLS],
            }
        ),
        hide_index=True,
    )

    st.subheader("First 100 records in the current selection")
    st.dataframe(
        fdf[BASE_COLS].head(100),
        hide_index=True,
        column_config={
            "Unit_Price": st.column_config.NumberColumn(format="%.2f"),
            "Total_Price": st.column_config.NumberColumn(format="%.2f"),
        },
    )

# ---------------------------------------------------------------- time
with tab_time:
    measures = {
        "Revenue": ("Total_Price", "sum"),
        "Units sold": ("Quantity", "sum"),
        "Order lines": ("Invoice_Number", "size"),
        "Invoices": ("Invoice_Number", "nunique"),
    }
    measure = st.selectbox("Monthly measure", list(measures))
    column, func = measures[measure]
    include_partial = st.checkbox(
        "Include the partial month at the end (December 2011)",
        value=False,
        help="The data ends on 9 December 2011, so that month looks like a sharp drop.",
    )
    monthly = fdf.groupby("Month")[column].agg(func).rename(measure)
    if not include_partial:
        trimmed = monthly[monthly.index < PARTIAL_MONTH]
        if not trimmed.empty:
            monthly = trimmed
    monthly.index = monthly.index.strftime("%Y-%m")

    st.subheader(f"{measure} by month")
    st.line_chart(monthly, x_label="Month", y_label=measure)
    st.caption("December 2011 covers only 1 to 9 December, so it is hidden unless you tick the box above.")

    st.subheader("Order lines by day of the week")
    weekday = (
        fdf["Weekday"].value_counts().reindex(DAY_ORDER, fill_value=0)
        .rename_axis("Day").reset_index(name="Order lines")
    )
    st.bar_chart(weekday, x="Day", y="Order lines", sort=False, x_label="Day of week")
    st.caption("The dataset contains no Saturday orders.")

# ---------------------------------------------------------------- rankings
with tab_rank:
    top_n = st.slider("Number of items to show", 5, 20, 10)
    left, right = st.columns(2)

    with left:
        st.subheader("Top products")
        rank_by = st.radio("Rank products by", ["Revenue", "Units sold"], horizontal=True)
        rank_col = "Total_Price" if rank_by == "Revenue" else "Quantity"
        top_products = (
            fdf.groupby("Product_Description")[rank_col].sum().nlargest(top_n).rename(rank_by)
        )
        fig = hbar(top_products, rank_by, "Product")
        st.pyplot(fig)
        plt.close(fig)

    with right:
        st.subheader("Top countries by revenue")
        exclude_uk = st.checkbox(
            "Exclude the United Kingdom",
            value=True,
            help="The UK is about 85% of revenue and hides the other countries.",
        )
        countries_df = fdf[~fdf["Country"].isin(NON_COUNTRY)]
        if exclude_uk:
            countries_df = countries_df[countries_df["Country"] != "United Kingdom"]
        if countries_df.empty:
            st.info("No countries to show with the current filters.")
        else:
            top_countries = (
                countries_df.groupby("Country")["Total_Price"].sum().nlargest(top_n).rename("Revenue")
            )
            fig = hbar(top_countries, "Revenue", "Country")
            st.pyplot(fig)
            plt.close(fig)
        st.caption("'Unspecified' and 'European Community' are not real countries and are left out.")

    st.subheader("Top customers by revenue")
    known = fdf[fdf["Customer_ID"] != "Unknown"]
    if known.empty:
        st.info("No identified customers in the current selection.")
    else:
        customers = (
            known.groupby("Customer_ID")
            .agg(Revenue=("Total_Price", "sum"), Invoices=("Invoice_Number", "nunique"),
                 Country=("Country", "first"))
            .nlargest(top_n, "Revenue")
            .reset_index()
        )
        st.dataframe(
            customers,
            hide_index=True,
            column_config={"Revenue": st.column_config.NumberColumn(format="%.2f")},
        )

# ---------------------------------------------------------------- statistics
with tab_stats:
    st.subheader("Summary statistics")
    stats = fdf[NUM_COLS].agg(["mean", "median", "min", "max", "std", "var"]).T
    stats["mode"] = fdf[NUM_COLS].mode().iloc[0]
    stats["range"] = stats["max"] - stats["min"]
    stats = stats[["mean", "median", "mode", "min", "max", "range", "std", "var"]]
    st.dataframe(stats.style.format("{:,.2f}"))

    st.subheader("Distribution")
    d1, d2, d3 = st.columns(3)
    variable = d1.selectbox("Variable", NUM_COLS)
    clip = d2.checkbox("Limit to the 99th percentile", value=True)
    log_x = d3.checkbox("Log scale on the x axis", value=False)

    values = fdf[variable]
    if clip:
        values = values[values <= values.quantile(0.99)]
    fig, ax = plt.subplots(figsize=(9, 4))
    sns.histplot(values, bins=50, log_scale=log_x, color="steelblue", ax=ax)
    ax.set_title(f"Distribution of {variable.replace('_', ' ')}")
    ax.set_xlabel(variable.replace("_", " "))
    ax.set_ylabel("Number of order lines")
    _, hist_col, _ = st.columns([1, 4, 1])
    with hist_col:
        st.pyplot(fig)
    plt.close(fig)

    st.subheader("Correlation")
    method = st.radio(
        "Method", ["Pearson", "Spearman"], horizontal=True,
        help="Spearman uses ranks, so it is less affected by very large orders.",
    )
    corr = fdf[NUM_COLS].corr(method=method.lower())
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, ax=ax)
    ax.set_title(f"{method} correlation")
    _, heat_col, _ = st.columns([1, 3, 1])
    with heat_col:
        st.pyplot(fig)
    plt.close(fig)
    st.caption(
        "Total_Price is Quantity x Unit_Price, so its correlations with those two "
        "columns are partly built in. The informative pair is Quantity and Unit_Price."
    )

# ---------------------------------------------------------------- insights
with tab_insights:
    st.subheader("Key insights from the analysis")
    st.caption("These come from the full cleaned dataset in the notebook. The filters do not change them.")
    st.markdown(
        """
- **The UK dominates.** It produces 84.8% of revenue and 91.6% of order lines.
- **Order lines are small and skewed.** The median quantity is 4 units against a mean of 10.35.
- **Revenue and volume rank differently.** The Regency Cakestand 3 Tier earns the most (174,156.54),
  while World War 2 Gliders sell the most units (54,951).
- **International revenue rests on a few accounts.** One customer provides 98.3% of Netherlands revenue,
  Ireland has three customers and Australia nine. Germany (94 customers) and France (87) are broader markets.
- **Cheaper items sell in larger quantities.** Spearman correlation between quantity and unit price is -0.41
  (Pearson only -0.09).
- **Revenue climbed in autumn 2011.** About 1.45 million in November against roughly 0.51 million in February.
  One year of data cannot show whether this repeats yearly.
- **Weekly pattern.** Thursday is the busiest day, Sunday the quietest, and there are no Saturday orders.
- **Data quality mattered.** Three sales worth 284,623.20 (2.8% of revenue) were reversed within minutes
  and were removed before the analysis.
        """
    )

st.sidebar.divider()
st.sidebar.caption("Devixo Solutions AI/ML Internship, Task 01. Author: M Faizan Khan.")
