# D2: Tableau Dashboard Wireframe & Interaction Architecture (Part D)

**Target Workbook:** `retail_retention.twbx` (Tableau Public)  
**Canvas Size:** Fixed Desktop `1366 x 768 px` (Single-screen fit, zero vertical/horizontal scrolling)

---

## 1. Visual Wireframe Layout (Grid Structure)

```text
+---------------------------------------------------------------------------------------------------+
| [TITLE] Retail Retention & Churn Risk Monitor (Online Retail II)     [GLOBAL FILTERS & TOGGLES]   |
| Subtitle: Monthly segment retention decisions to protect GBP revenue  [Country v] [Date] [Metric] |
+---------------------------------------------------------------------------------------------------+
| [KPI 1]          | [KPI 2]          | [KPI 3]          | [KPI 4]          | [KPI 5]               |
| Net Revenue (£)  | Return Rate (%)  | Active Customers | High-Risk Churn  | CONTROL TOTAL         |
| £14.6M           | 7.1%             | 5,878            | 1,420 (24.2%)    | Rows: 1,027,017       |
+---------------------------------------------------------------------------------------------------+
| [V2: PRIMARY DRIVER VIEW - 60% Width]                  | [V3: GEOGRAPHIC BREAKDOWN - 40% Width]   |
| Monthly Revenue & Segment Retention Trend              | Net Revenue & Churn Risk by Country      |
| (Line chart by Segment; Dec 2011 annotated)            | (Sorted horizontal bars, zero baseline)  |
| -> Click any month to filter V3 & V4                   | -> Click country to filter V2 & V4         |
+--------------------------------------------------------+------------------------------------------+
| [V4: CUSTOMER SEGMENT & CHURN ACTION MATRIX - 65% W]   | [V5: EXTREME ANOMALY CONTEXT - 35% W]    |
| Segment Summary & Predicted Churn Score Table          | Daily Sales Baseline vs. Extreme Orders  |
| (Columns: Segment, Customers, Avg Spend, Return %,     | (Highlights Invoice 581483 & C581484       |
|  Predicted Churn Prob, Recommended Retention Offer)    |  without distorting main KPI axes)       |
+---------------------------------------------------------------------------------------------------+
