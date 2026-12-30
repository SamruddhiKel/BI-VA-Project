"""Run from the project folder: python prep/run.py data/raw/online_retail_II.xlsx"""
import hashlib, pathlib, sys, datetime
import duckdb
import pandas as pd   # used only to read the Excel workbook

here = pathlib.Path(__file__).parent
src = pathlib.Path(sys.argv[1])
out = pathlib.Path("data/out"); out.mkdir(parents=True, exist_ok=True)
con = duckdb.connect(str(out / "retail_dw.duckdb"))

# S1: load both sheets as text into staging
sheets = pd.read_excel(src, sheet_name=None, dtype=object)
raw = pd.concat([s.assign(sheet=n) for n, s in sheets.items()], ignore_index=True)
raw.columns = ["invoice", "stock_code", "description", "quantity", "invoice_date",
               "price", "customer_id", "country", "sheet"]
raw = raw.apply(lambda c: c.map(lambda v: None if pd.isna(v) else str(v)))
raw.insert(0, "row_id", range(1, len(raw) + 1))
con.execute("CREATE OR REPLACE TABLE stg_raw_lines AS SELECT * FROM raw")

for f in ["01_rules.sql", "02_reports.sql"]:
    con.execute((here / f).read_text())

for table, name in [("defect_profile", "defect_profile"), ("reconciliation", "reconciliation"),
                    ("rows_set_aside", "rows_set_aside"), ("delivered", "provisional_delivered"),
                    ("checks", "checks")]:
    con.execute(f"COPY {table} TO '{(out / (name + '.csv')).as_posix()}' (HEADER)")

for t in ["reconciliation", "defect_profile", "checks"]:
    print(f"\n{t}"); con.sql(f"SELECT * FROM {t}").show(max_width=120)
print(con.sql("SELECT reason, count(*) AS n, sum(amount) AS gbp FROM rows_set_aside GROUP BY 1 ORDER BY 1"))

with open(out / "run_log.txt", "a", encoding="utf-8") as log:
    log.write(f"{datetime.datetime.now().isoformat(timespec='seconds')} sha256="
              f"{hashlib.sha256(src.read_bytes()).hexdigest()} rows={len(raw)} duckdb={duckdb.__version__}\n")
if con.execute("SELECT count(*) FROM checks WHERE status = 'FAIL'").fetchone()[0]:
    sys.exit("A check FAILED")
