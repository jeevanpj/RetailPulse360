# RetailPulse 360 – Retail Business Intelligence & Customer Analytics

End-to-end portfolio project demonstrating Python ETL, SQL analysis, customer
RFM segmentation, and an interactive Streamlit dashboard, with a Power BI build guide.

## Dataset
Supports the UCI Online Retail dataset (ID 352), source:
https://doi.org/10.24432/C5BW33

It contains historical transactions for a UK-based online retailer
(2010-12-01 to 2011-12-09). The supplied sample data is synthetic and is only
for testing the workflow. Run `python run_project.py --source uci` to fetch
the real dataset, or `--source sample` to use the sample.

## Scope and limitations
This project calculates sales revenue (Quantity × UnitPrice), orders, customers,
product/country trends, and RFM-based customer groups. The source does not
include product costs, inventory snapshots, carrier details, delivery timestamps,
or marketing spend. Do not describe revenue as profit or claim stockout,
delivery-performance, or campaign-attribution analysis.

## Outputs
`data/processed/` receives fact_sales.csv, dim_customer.csv, dim_product.csv,
dim_country.csv, dim_date.csv, customer_rfm.csv and pipeline_summary.json.

## Tools
Python, Pandas, scikit-learn, SQL (MySQL syntax), Streamlit, Plotly, Power BI Desktop.

## Power BI
Follow `docs/POWER_BI_GUIDE.md`. A `.pbix` file is not included; create the
report in Power BI Desktop during the learning stage.
