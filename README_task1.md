# Online Retail Sales Analysis

**Devixo Solutions AI/ML Internship Program, Task 01: Python Programming, Data Analysis & Visualization**

A complete data analysis workflow on a real-world e-commerce dataset: loading, understanding, cleaning, exploratory analysis, statistics, visualization, insights and an interactive Streamlit dashboard.

**Author:** M Faizan Khan

---

## Project objective

Build a full analysis pipeline from raw data to conclusions, and practise:

- Python programming for data analysis
- Dataset loading and exploration
- Data cleaning and preprocessing
- Exploratory data analysis (EDA) and statistical analysis
- Data visualization and insight generation
- Technical documentation and GitHub project organization

## Dataset

- **Name:** Online Retail (E-Commerce Data)
- **Source:** Kaggle, https://www.kaggle.com/datasets/carrie1/ecommerce-data (file `data.csv`)
- **Description:** transactions of a UK-based online retailer from 1 December 2010 to 9 December 2011.
- **Size:** 541,909 rows and 8 columns in the raw file; 522,501 rows and 9 columns after cleaning (the extra column is `Total_Price`).

| Column (renamed) | Original name | Meaning |
|---|---|---|
| `Invoice_Number` | `InvoiceNo` | Invoice identifier; numbers starting with "C" are cancellations |
| `Product_Code` | `StockCode` | Product identifier |
| `Product_Description` | `Description` | Product name |
| `Quantity` | `Quantity` | Units on the order line |
| `Invoice_Date` | `InvoiceDate` | Date and time of the invoice |
| `Unit_Price` | `UnitPrice` | Price per unit (currency not stated in the data) |
| `Customer_ID` | `CustomerID` | Customer identifier |
| `Country` | `Country` | Customer's country |
| `Total_Price` | (added) | `Quantity x Unit_Price` |

## Technologies and libraries

- **Language and environment:** Python 3, Jupyter Notebook
- **Libraries:** Pandas, NumPy, Matplotlib, Seaborn, Streamlit

## Project workflow

1. **Data loading and understanding:** load the CSV (ISO-8859-1 encoding), inspect structure, types and missing values.
2. **Data cleaning and preprocessing:**
   - removed 1,454 rows with no product description
   - removed 5,268 exact duplicate rows
   - kept the 24.93% of rows without a customer ID as "Unknown", because they are valid sales
   - converted `Invoice_Date` to datetime and `Customer_ID` to text
   - renamed columns and standardised country names (EIRE, RSA, USA)
   - moved 9,251 cancelled invoices into a separate returns table
   - removed 1,058 rows with zero or negative prices and 2,374 non-product lines (postage, fees, manual entries)
   - removed three large sales (284,623.20, 2.8% of revenue) that were reversed within minutes by cancellations
3. **Exploratory and statistical analysis:** descriptive statistics, outlier checks (IQR), Pearson and Spearman correlations, revenue by product, country and customer, and customer concentration by country.
4. **Data visualization:** ten charts (histogram, bar, pie, scatter, line, box, heatmap, count, pair and violin plots).
5. **Insights and conclusion:** 14 written insights and a final conclusion.
6. **Streamlit dashboard:** interactive filters, KPIs, charts and statistics.

## Major findings

- The UK produces 84.8% of revenue and 91.6% of order lines.
- Order lines are small and right-skewed: the median quantity is 4 units against a mean of 10.35.
- The highest-revenue product (Regency Cakestand 3 Tier, 174,156.54) is not the best seller by units (World War 2 Gliders, 54,951).
- International revenue rests on a few accounts: one customer provides 98.3% of Netherlands revenue, while Germany and France have broad customer bases.
- Cheaper items are bought in larger quantities (Spearman -0.41, Pearson -0.09).
- Monthly revenue rose from about 0.51 million in February 2011 to about 1.45 million in November 2011.
- No orders are recorded on Saturdays; Thursday is the busiest day.
- Three reversed sales would have distorted the revenue, rankings and correlations if left in.

## Visualizations

| | |
|---|---|
| ![Quantity distribution](images/visualization_01.png) | ![Top products](images/visualization_02.png) |
| ![Monthly revenue](images/visualization_05.png) | ![Correlation heatmap](images/visualization_07.png) |

All ten charts are in the `images/` folder.

## Streamlit dashboard

An interactive dashboard with date, country and customer filters, KPIs, monthly trends, product, country and customer rankings, summary statistics, a distribution chart and a correlation heatmap.

![Dashboard overview](images/dashboard_overview.png)

## Project structure

```
Task_01_AI_ML/
├── dataset/
│   ├── data.csv                  raw Kaggle file
│   └── cleaned_data.csv.gz       cleaned data exported by the notebook
├── notebook/
│   └── Task_01_Data_Analysis.ipynb
├── images/                       saved charts and dashboard screenshot
├── report/
│   └── Task_01_Report.pdf
├── app/
│   └── app.py                    Streamlit dashboard
├── README.md
├── requirements.txt
└── .gitignore
```

## How to run

1. Open a terminal in the project folder and create and activate a virtual environment:

   ```
   python -m venv venv
   venv\Scripts\activate
   ```

   On macOS or Linux use `source venv/bin/activate`.

2. Install the dependencies:

   ```
   pip install -r requirements.txt
   ```

3. **Notebook:** open `notebook/Task_01_Data_Analysis.ipynb` with `jupyter notebook` and run all cells. It reads `dataset/data.csv` and writes `dataset/cleaned_data.csv.gz`.

4. **Dashboard:** from the project folder run:

   ```
   streamlit run app/app.py
   ```

   The dashboard reads `dataset/cleaned_data.csv.gz`, which is included in the repository, so it runs without re-running the notebook. It needs Streamlit 1.50 or newer.

## Author

M Faizan Khan, Devixo Solutions AI/ML Internship Program, Task 01.
