# D6: Two-Version Data Story & Data Ethics Statement (Part D)

**Project:** Retail Retention BI — Online Retail II (GBP)  
**Author:** Xuanyi Meng (Visual Analytics & Data Science Lead)

---

## Version 1: Executive Summary & Action Plan (For Marketing Manager)

### Key Takeaways
1. **Revenue Protection Opportunity:** Across 1,033,036 cleaned transactions, gross sales reached **£20.48M**, but returns and cancellations eroded **7.9% (£1.62M)**, leaving **£18.86M** in net revenue.
2. **Seasonal Churn Window:** Order volume peaks sharply every October–November before dropping post-holiday. Proactive retention offers must launch in **September–October** rather than after Q4 churn occurs.
3. **Targeted Offer Allocation (No Blanket Discounting):**
   - **High-Risk Champions & Loyal Customers:** Issue high-value **VIP Win-Back Vouchers (£15 off)** to protect top-tier LTV.
   - **High-Risk Standard / At-Risk Buyers:** Deploy targeted **10% Re-engagement Discounts**.
   - **High-Return Customers (>25% Return Rate):** Send **Sizing & Product Fit Guides** instead of margin-eroding discounts.

---

## Version 2: Technical Methodology, Model Evaluation & Caveats (For Domain Specialists)

### 1. Feature Engineering & Dimensionality Reduction (D3)
- Engineered **8 customer-level behavioral features** on the pre-September 2011 observation window: `Recency`, `Frequency`, `Monetary`, `AvgOrderValue`, `ReturnRate`, `ProductDiversity`, `Tenure`, and `Country`.
- Applied **PCA** and **Min-Max Normalized Parallel Coordinates** (`analytics/d3_pca_biplot.html`, `d3_parallel_coordinates.html`) to separate behavioral segments (`Champions`, `Loyal Customers`, `At-Risk`, `Hibernating`).
- **Linearity Limitation:** PCA captures only linear variance combinations; non-linear tail behaviors (e.g., wholesale bulk buyers) are preserved via log-scaled RFM clustering and interactive parallel coordinates.

### 2. Churn Prediction Model Performance (D5)
- Trained a **Random Forest Classifier** (`n_estimators=150, max_depth=8`) predicting whether active customers churned in the post-September 2011 evaluation window (`n=1,313` test customers).
- **Evaluation Metrics:** Achieved **Precision = 0.759** and **Recall = 0.803** (overall accuracy `0.75`), prioritizing high recall so marketing captures >80% of genuinely churning accounts.

### 3. Critical Data Caveats & Anomaly Context
- **Partial December 2011 Coverage:** Transaction records end on **December 9, 2011**; apparent December drops reflect incomplete month collection rather than business collapse.
- **Unidentified Guest Orders:** Approximately **22.77%** of rows lack a `Customer ID` (`Guest / No ID`); these are retained in macro revenue KPIs (`V1`–`V3`) for full reconciliation against M2 Control Totals but excluded from customer-level churn scoring (`V4`).
- **Extreme Bulk & Cancellation Outliers:** Massive single orders—most notably Invoice `581483` (80,995 units) and its immediate reversal `C581484`—are isolated in `V5` so they do not distort daily baseline trends.

---

## Data Ethics & Responsible Analytics Statement
- **Privacy & Pseudonymization:** Analysis relies strictly on pseudonymous numerical `Customer ID` keys with zero personally identifiable information (PII) such as names, emails, or street addresses.
- **Fairness & Bias Mitigation:** Excluding guest transactions (`22.77%`) from predictive scoring prevents erroneous profiling of unauthenticated shoppers, while segment-specific offers prevent algorithmic bias from penalizing high-return customers who simply need better product information.
