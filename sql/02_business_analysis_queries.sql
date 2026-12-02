USE retailpulse360;
-- Overall KPIs
SELECT ROUND(SUM(Revenue),2) total_revenue, COUNT(DISTINCT InvoiceNo) total_orders,
 COUNT(DISTINCT CustomerID) unique_customers,
 ROUND(SUM(Revenue)/NULLIF(COUNT(DISTINCT InvoiceNo),0),2) average_order_value
FROM fact_sales;
-- Monthly revenue
SELECT DATE_FORMAT(InvoiceDate,'%Y-%m') year_month, ROUND(SUM(Revenue),2) revenue
FROM fact_sales GROUP BY year_month ORDER BY year_month;
-- Top products
SELECT StockCode, SUM(Quantity) units_sold, ROUND(SUM(Revenue),2) revenue
FROM fact_sales GROUP BY StockCode ORDER BY revenue DESC LIMIT 10;
-- Country performance
SELECT Country, COUNT(DISTINCT InvoiceNo) orders, COUNT(DISTINCT CustomerID) customers,
 ROUND(SUM(Revenue),2) revenue FROM fact_sales GROUP BY Country ORDER BY revenue DESC;
-- Customer segments
SELECT Segment, COUNT(*) customers, ROUND(AVG(Recency),1) avg_recency,
 ROUND(AVG(Frequency),1) avg_orders, ROUND(AVG(Monetary),2) avg_monetary
FROM customer_rfm GROUP BY Segment ORDER BY customers DESC;
-- Weekday sales
SELECT DAYNAME(InvoiceDate) weekday, ROUND(SUM(Revenue),2) revenue
FROM fact_sales GROUP BY DAYOFWEEK(InvoiceDate),DAYNAME(InvoiceDate)
ORDER BY DAYOFWEEK(InvoiceDate);
