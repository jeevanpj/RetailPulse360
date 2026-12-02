# Power BI Desktop – build guide

Import these CSVs from `data/processed/` using Home → Get data → Text/CSV:
fact_sales, dim_customer, dim_product, dim_country, dim_date, customer_rfm.
Choose Transform Data to check types, then Close & Apply.

## Model relationships
Create one-to-many relationships:
- dim_customer[CustomerID] → fact_sales[CustomerID]
- dim_product[StockCode] → fact_sales[StockCode]
- dim_country[Country] → fact_sales[Country]
- dim_date[Date] → fact_sales[InvoiceDate] (convert InvoiceDate to date-only in
  Power Query if needed before relating).
Keep customer_rfm separate initially to avoid ambiguous filter paths.

## DAX measures (create in fact_sales)
Total Revenue = SUM(fact_sales[Revenue])
Total Orders = DISTINCTCOUNT(fact_sales[InvoiceNo])
Unique Customers = DISTINCTCOUNT(fact_sales[CustomerID])
Units Sold = SUM(fact_sales[Quantity])
Average Order Value = DIVIDE([Total Revenue], [Total Orders])
Revenue per Customer = DIVIDE([Total Revenue], [Unique Customers])

## Suggested report pages
1. Executive Overview: KPI cards, monthly revenue line chart, revenue by country,
   date and country slicers.
2. Product Performance: top products by revenue, units sold, product detail table.
3. Customer Intelligence: scatter plot of Frequency vs Monetary coloured by Segment,
   customer table with Recency, Frequency, Monetary and Segment.

Use a clean theme, clear chart titles and currency formatting. Sort YearMonth
chronologically. Add insights only after interpreting the actual visuals.

## Interpretation limits
Revenue is not profit. The dataset does not include cost, stock levels, shipping
carrier, delivery timestamps or marketing spend. RFM clusters are algorithmic
groups, not verified customer personas. This package does not include a PBIX file;
you will create it in Power BI Desktop as part of the guided build.
