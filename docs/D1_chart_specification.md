# D1: Chart Specification & Visual Encoding Standards (Part D)

**Project:** Retail Retention BI (Online Retail II)  
**Decision Question:** Which customer segments should receive a retention offer each month to reduce churn and protect revenue?  
**Target Audience:** Marketing Manager (Executive view) & Technical Reviewers (Analytical view)

---

## 1. Visual Design Principles & Accessibility
- **Color Palette (Colorblind-Safe Okabe-Ito / Viridis adapted):**
  - Primary Brand / Active Customers: `#0072B2` (Blue)
  - High-Value / Retained Champions: `#009E73` (Bluish Green)
  - At-Risk / Churn Warning: `#D55E00` (Vermilion / Orange-Red)
  - Returns / Cancellations / Negative Impact: `#CC79A7` (Reddish Purple)
  - Neutral / Baseline / Historical Context: `#999999` (Medium Grey)
- **Chart Hygiene Rules:**
  - Zero 3D effects, zero dual-axis charts with mismatched scales, zero decorative chartjunk.
  - All bar charts start at a **zero baseline**.
  - Action-oriented takeaway titles (e.g., *"Returns erode ~7% of gross revenue"* instead of *"Monthly Revenue and Returns"*).
  - Currency explicitly formatted in **GBP (£)**; row counts reconciled via a **Control Total** card.

---

## 2. View-by-View Chart & Encoding Specification

| View ID | View Name | Chart Type | X-Axis / Columns | Y-Axis / Rows | Color / Size Encoding | Interactivity & Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **V1** | **Executive KPI Strip** | KPI Big Number Cards (Max 6) | N/A (Grid layout) | Net Revenue (£), Gross Revenue (£), Return Rate (%), Active Customers, High-Risk Churn Count, **Control Total (Rows & £)** | Conditional badge color for Return Rate & Churn Risk | Reconciles exact data integrity against M2 delivery; updates dynamically via global filters. |
| **V2** | **Monthly Revenue & Retention Trend** | Multi-line Chart (with Dec 2011 partial-month annotation) | Invoice Month (`2009-12` to `2011-12`) | Net Revenue (£) / Gross Revenue (£) (Parameter switch) | Line color by Customer Segment (Champions, Loyal, At-Risk, Hibernating) | **Primary Driver View:** Clicking a month filters V3 (Country) and V4 (Segment Table). |
| **V3** | **Geographic Revenue & Churn Breakdown** | Horizontal Sorted Bar Chart | Net Revenue (£) (Zero baseline) | Top 10 Countries (UK vs. International) | Color intensity by Average Churn Probability (%) | Identifies regional retention priorities; linked filter to V2 and V4. |
| **V4** | **Customer Segment & Churn Action Matrix** | Highlight Table / Scatter Plot | Recency (Days) or Segment Name | Frequency / Monetary Value (£) | Color by Predicted Churn Risk (`High / Medium / Low`) | **Details-on-Demand:** Tooltip displays Customer ID, Return Rate, Product Diversity, and Recommended Offer. |
| **V5** | **Extreme Order & Cancellation Anomaly View** | Time-Series Spike / Context Scatter | Invoice Date | Order Quantity / Net Amount (£) | Highlight color (`#D55E00`) for outliers (e.g., Invoice `581483` & `C581484`) vs. Grey (`#999999`) normal range | Places massive wholesale/cancelled orders in context of daily baseline without distorting KPI scales. |
| **V6** | **Multidimensional Customer Structure (Python/Plotly)** | 2D PCA Biplot + Interactive Parallel Coordinates | PC1 (Spending & Frequency) / Standardized Feature Axes | PC2 (Recency & Return Behavior) / Normalized Values `[0,1]` | Color by K-Means / Behavioral Segment | Exported as standalone HTML (`d3_pca_parallel.html`) to overcome Tableau's native PCA limitation. |
