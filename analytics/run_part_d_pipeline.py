import os
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, precision_score, recall_score
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# 1. Setup paths
RAW_PATH = os.path.join("data", "raw", "online_retail_II.xlsx")
OUT_DIR = os.path.join("data", "out")
ANALYTICS_DIR = "analytics"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(ANALYTICS_DIR, exist_ok=True)

print("1/5 Loading Online Retail II Excel sheets (this takes ~20 seconds)...")
df_0910 = pd.read_excel(RAW_PATH, sheet_name="Year 2009-2010")
df_1011 = pd.read_excel(RAW_PATH, sheet_name="Year 2010-2011")
df = pd.concat([df_0910, df_1011], ignore_index=True)

# Clean column names & basic types
df.columns = [c.strip() for c in df.columns]
df["Invoice"] = df["Invoice"].astype(str).str.strip()
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df["TotalAmount"] = df["Quantity"] * df["Price"]
df["IsCancelled"] = df["Invoice"].str.startswith("C") | (df["Quantity"] < 0)

# Remove exact duplicates to match standard cleaned baseline (~1.03M rows)
df_clean = df.drop_duplicates().copy()
df_clean["InvoiceMonth"] = df_clean["InvoiceDate"].dt.to_period("M").astype(str)
df_clean["InvoiceDay"] = df_clean["InvoiceDate"].dt.date

print(f"Cleaned rows: {len(df_clean):,} | Net Revenue (£): {df_clean['TotalAmount'].sum():,.2f}")

# 2. Engineer 8 Customer Features (for rows with valid Customer ID)
print("2/5 Engineering 8 customer-level features...")
cust_df = df_clean.dropna(subset=["Customer ID"]).copy()
cust_df["Customer ID"] = cust_df["Customer ID"].astype(int)

# Split observation window (before 2011-09-01) and churn label window (last ~100 days)
cutoff_date = pd.Timestamp("2011-09-01")
max_date = cust_df["InvoiceDate"].max()

obs_df = cust_df[cust_df["InvoiceDate"] < cutoff_date].copy()
future_df = cust_df[(cust_df["InvoiceDate"] >= cutoff_date) & (~cust_df["IsCancelled"])]
active_future_ids = set(future_df["Customer ID"].unique())

# Compute features on observation window
valid_orders = obs_df[~obs_df["IsCancelled"]]
returns = obs_df[obs_df["IsCancelled"]]

agg_valid = valid_orders.groupby("Customer ID").agg(
    LastPurchase=("InvoiceDate", "max"),
    FirstPurchase=("InvoiceDate", "min"),
    Frequency=("Invoice", "nunique"),
    Monetary=("TotalAmount", "sum"),
    ProductDiversity=("StockCode", "nunique"),
    Country=("Country", lambda x: x.mode()[0] if not x.mode().empty else "Unknown")
).reset_index()

agg_returns = returns.groupby("Customer ID").agg(
    ReturnAmount=("TotalAmount", lambda x: abs(x.sum())),
    ReturnCount=("Invoice", "nunique")
).reset_index()

features = pd.merge(agg_valid, agg_returns, on="Customer ID", how="left").fillna({"ReturnAmount": 0, "ReturnCount": 0})
features["Recency"] = (cutoff_date - features["LastPurchase"]).dt.days
features["Tenure"] = (cutoff_date - features["FirstPurchase"]).dt.days + 1
features["AvgOrderValue"] = features["Monetary"] / features["Frequency"].replace(0, 1)
features["ReturnRate"] = features["ReturnAmount"] / (features["Monetary"] + features["ReturnAmount"]).replace(0, 1)

# Behavioral Segmentation (K-Means on log-transformed RFM)
rfm_log = np.log1p(features[["Recency", "Frequency", "Monetary"]].clip(lower=0))
rfm_scaled = StandardScaler().fit_transform(rfm_log)
kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
features["Cluster"] = kmeans.fit_predict(rfm_scaled)

# Rank clusters by Monetary mean to assign intuitive segment names
cluster_order = features.groupby("Cluster")["Monetary"].mean().sort_values(ascending=False).index.tolist()
segment_names = ["Champions", "Loyal Customers", "At-Risk", "Hibernating"]
cluster_map = {c: segment_names[i] for i, c in enumerate(cluster_order)}
features["Segment"] = features["Cluster"].map(cluster_map)

# 3. D3: PCA & Parallel Coordinates (Plotly HTML)
print("3/5 Running PCA and generating D3 interactive HTML...")
num_cols = ["Recency", "Frequency", "Monetary", "AvgOrderValue", "ReturnRate", "ProductDiversity", "Tenure"]
X_scaled = StandardScaler().fit_transform(features[num_cols].fillna(0))

pca = PCA(n_components=2, random_state=42)
pca_coords = pca.fit_transform(X_scaled)
features["PC1"] = pca_coords[:, 0]
features["PC2"] = pca_coords[:, 1]
var_exp = pca.explained_variance_ratio_ * 100

fig_pca = px.scatter(
    features, x="PC1", y="PC2", color="Segment",
    hover_data=["Customer ID", "Country", "Monetary", "Frequency", "Recency", "ReturnRate"],
    title=f"D3: Customer PCA Structure (PC1: {var_exp[0]:.1f}% var, PC2: {var_exp[1]:.1f}% var)",
    color_discrete_map={"Champions": "#009E73", "Loyal Customers": "#0072B2", "At-Risk": "#D55E00", "Hibernating": "#999999"},
    opacity=0.75
)
fig_pca.write_html(os.path.join(ANALYTICS_DIR, "d3_pca_biplot.html"))

# Normalized Parallel Coordinates (sampled up to 1,500 customers for smooth browser rendering)
sample_pc = features.sample(n=min(1500, len(features)), random_state=42).copy()
norm_vals = MinMaxScaler().fit_transform(sample_pc[num_cols])
norm_df = pd.DataFrame(norm_vals, columns=num_cols)
norm_df["SegmentCode"] = sample_pc["Segment"].map({"Champions": 3, "Loyal Customers": 2, "At-Risk": 1, "Hibernating": 0}).values

fig_par = px.parallel_coordinates(
    norm_df, color="SegmentCode", dimensions=num_cols,
    title="D3: Normalized Customer Features Parallel Coordinates (0=Hibernating to 3=Champions)",
    color_continuous_scale=["#999999", "#D55E00", "#0072B2", "#009E73"]
)
fig_par.write_html(os.path.join(ANALYTICS_DIR, "d3_parallel_coordinates.html"))

# 4. D5: Churn Prediction Model (Precision / Recall + Scoring)
print("4/5 Training Churn Prediction Model (D5)...")
features["Churned"] = (~features["Customer ID"].isin(active_future_ids)).astype(int)
X_train, X_test, y_train, y_test = train_test_split(X_scaled, features["Churned"], test_size=0.25, random_state=42, stratify=features["Churned"])

clf = RandomForestClassifier(n_estimators=150, max_depth=8, random_state=42)
clf.fit(X_train, y_train)
y_pred = clf.predict(X_test)

prec = precision_score(y_test, y_pred)
rec = recall_score(y_test, y_pred)
print(f"Churn Model Test Metrics -> Precision: {prec:.3f} | Recall: {rec:.3f}")
print(classification_report(y_test, y_pred, target_names=["Retained (0)", "Churned (1)"]))

# Score all customers & assign recommended retention action
features["Churn_Probability"] = clf.predict_proba(X_scaled)[:, 1].round(3)
features["Churn_Risk_Tier"] = pd.cut(features["Churn_Probability"], bins=[-0.01, 0.4, 0.7, 1.01], labels=["Low Risk", "Medium Risk", "High Risk"])

def recommend_offer(row):
    if row["Segment"] in ["Champions", "Loyal Customers"] and row["Churn_Risk_Tier"] == "High Risk":
        return "VIP Win-Back Voucher (£15 off)"
    elif row["Churn_Risk_Tier"] == "High Risk":
        return "Re-engagement 10% Discount"
    elif row["ReturnRate"] > 0.25:
        return "Sizing/Product Fit Guide (No Discount)"
    else:
        return "Standard Loyalty Newsletter"

features["Recommended_Offer"] = features.apply(recommend_offer, axis=1)
features.to_csv(os.path.join(OUT_DIR, "customer_features_scored.csv"), index=False)

# 5. Export Aggregated Extracts for Tableau Public (V1-V5)
print("5/5 Exporting lightweight CSV extracts for Tableau Public...")
df_labeled = pd.merge(df_clean, features[["Customer ID", "Segment", "Churn_Risk_Tier"]], on="Customer ID", how="left")
df_labeled["Segment"] = df_labeled["Segment"].fillna("Guest / No ID")
df_labeled["Churn_Risk_Tier"] = df_labeled["Churn_Risk_Tier"].astype(str).replace("nan", "Unknown")

agg_monthly = df_labeled.groupby(["InvoiceMonth", "Country", "Segment", "Churn_Risk_Tier"]).agg(
    Row_Count=("Invoice", "count"),
    Order_Count=("Invoice", "nunique"),
    Gross_Revenue_GBP=("TotalAmount", lambda x: x[x > 0].sum()),
    Return_Loss_GBP=("TotalAmount", lambda x: abs(x[x < 0].sum())),
    Net_Revenue_GBP=("TotalAmount", "sum")
).reset_index()
agg_monthly.to_csv(os.path.join(OUT_DIR, "agg_monthly_country_segment.csv"), index=False)

daily_anomaly = df_clean.groupby("InvoiceDay").agg(
    Daily_Net_GBP=("TotalAmount", "sum"),
    Daily_Qty=("Quantity", "sum"),
    Max_Single_Order_Qty=("Quantity", "max"),
    Min_Single_Order_Qty=("Quantity", "min")
).reset_index()
daily_anomaly.to_csv(os.path.join(OUT_DIR, "daily_anomaly_context.csv"), index=False)

print("DONE! All D3 HTML charts and Tableau CSV extracts generated successfully.")
