CREATE DATABASE IF NOT EXISTS retailpulse360;
USE retailpulse360;
CREATE TABLE dim_customer (
 CustomerID BIGINT PRIMARY KEY, Country VARCHAR(100), FirstPurchase DATETIME,
 LastPurchase DATETIME, TransactionLines INT);
CREATE TABLE dim_product (
 StockCode VARCHAR(50) PRIMARY KEY, Description VARCHAR(255),
 UnitsSold BIGINT, Revenue DECIMAL(14,2));
CREATE TABLE dim_country (
 Country VARCHAR(100) PRIMARY KEY, Orders INT, Customers INT, Revenue DECIMAL(14,2));
CREATE TABLE dim_date (
 `Date` DATE PRIMARY KEY, `Year` INT, `Quarter` VARCHAR(5), MonthNo INT,
 `Month` VARCHAR(20), YearMonth VARCHAR(7), DayName VARCHAR(15), WeekdayNo INT);
CREATE TABLE fact_sales (
 InvoiceNo VARCHAR(30), InvoiceDate DATETIME, CustomerID BIGINT, StockCode VARCHAR(50),
 Quantity INT, UnitPrice DECIMAL(12,2), Revenue DECIMAL(14,2), Country VARCHAR(100),
 INDEX idx_date(InvoiceDate), INDEX idx_customer(CustomerID), INDEX idx_product(StockCode));
CREATE TABLE customer_rfm (
 CustomerID BIGINT PRIMARY KEY, LastPurchase DATETIME, Frequency INT,
 Monetary DECIMAL(14,2), Recency INT, Segment VARCHAR(30));
