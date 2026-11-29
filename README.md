# Online Retail Executive BI Dashboard

Interactive Streamlit dashboard for a UK-based online gift retailer (Dec 2010 to Dec 2011).
BIDM Section 5, Assignment 3.

**Live URL:** https://bidm-bi-app-gqdattzegg7dnw6zckq6jm.streamlit.app/

**Repo:** https://github.com/habibaabdallaha5-pixel/bidm-bi-app

![Dashboard](screenshots/01_dashboard.png)

## Data
- **Source:** UCI Machine Learning Repository, *Online Retail* dataset (Chen, D., 2015), real transactions of a UK-registered online retailer. https://archive.ics.uci.edu/dataset/352/online+retail
- **License:** CC BY 4.0 (attribution required, included here).
- **Cleaning:** removed cancelled invoices (InvoiceNo starting with "C"), non-positive quantity or price, non-product codes (postage, manual, bank charges), rows without CustomerID or description. 541,909 rows became 396,337 clean lines.
- **Derived field:** `Category` is assigned by keyword rules on the product description (the original data has no category). It is an approximation made for this project.
- **Aggregation:** to stay under the 25 MB limit, lines are aggregated to invoice x category (89,029 rows, 6 MB) in `data/online_retail_orders.csv`. Currency is GBP.

## Features
- 4 sidebar filters: date range, country, product category, minimum order value (with empty-state warning)
- 4 KPI cards with deltas against the previous period of equal length
- 5 Plotly charts: monthly trend, category comparison, customer frequency vs revenue (drill-down), weekday x hour heatmap, top countries
- Automated insight callout that changes with the filters
- Filtered CSV download
- Relative paths, `@st.cache_data`, custom theme in `.streamlit/config.toml`

## Run locally
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1   # Windows; use source .venv/bin/activate on Mac/Linux
pip install -r requirements.txt
streamlit run app.py
```

## Business recommendations
1. **Plan stock and cash for Q4.** Revenue climbs from September and peaks in November (about £1.14M). Order inventory early for Sep to Nov.
2. **Reduce dependence on the UK.** The UK is about 83% of sales. Ireland (EIRE), the Netherlands, Germany and France are the next largest, so target them with shipping offers and wholesale terms.
3. **Focus on Home Decor and Kitchen & Dining and time the campaigns.** These two categories bring roughly half of revenue. Sales peak Tuesday to Thursday around 10:00 to 15:00 and there are no Saturday orders, so schedule emails and promotions on those days.
