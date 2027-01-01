CREATE OR REPLACE TABLE defect_profile AS
WITH t AS (
  SELECT *, row_number() OVER (PARTITION BY invoice, stock_code, description, qty, invoice_ts,
                               unit_price, customer_id, country ORDER BY row_id) AS copy_no
  FROM v_typed),
c AS (
  SELECT 'missing Customer ID' AS check_name, amount FROM t WHERE customer_id IS NULL
  UNION ALL SELECT 'missing Description', amount FROM t WHERE description IS NULL OR trim(description) = ''
  UNION ALL SELECT 'cancellation invoice (C...)', amount FROM t WHERE starts_with(invoice, 'C')
  UNION ALL SELECT 'quantity <= 0 and not cancellation', amount FROM t WHERE qty <= 0 AND NOT starts_with(invoice, 'C')
  UNION ALL SELECT 'price == 0', amount FROM t WHERE unit_price = 0
  UNION ALL SELECT 'price < 0', amount FROM t WHERE unit_price < 0
  UNION ALL SELECT 'non-product StockCode', amount FROM t WHERE NOT regexp_full_match(stock_code, '[0-9]{5}[A-Za-z]{0,2}')
  UNION ALL SELECT 'exact duplicate (extra copies, both sheets)', amount FROM t WHERE copy_no > 1)
SELECT check_name, count(*) AS n_rows,
       round(100.0 * count(*) / (SELECT count(*) FROM v_typed), 2) AS pct_rows,
       round(sum(amount), 2) AS gbp
FROM c GROUP BY check_name ORDER BY n_rows DESC;

CREATE OR REPLACE TABLE reconciliation AS
SELECT 1 AS line, 'rows read' AS item, count(*) AS n_rows, sum(amount) AS gbp FROM v_typed
UNION ALL SELECT 2, 'rows delivered', count(*), sum(amount) FROM delivered
UNION ALL SELECT 3, 'rows set aside', count(*), sum(amount) FROM rows_set_aside
UNION ALL SELECT 4, 'gap',
  (SELECT count(*) FROM v_typed) - (SELECT count(*) FROM delivered) - (SELECT count(*) FROM rows_set_aside),
  (SELECT sum(amount) FROM v_typed) - (SELECT sum(amount) FROM delivered) - (SELECT sum(amount) FROM rows_set_aside);

CREATE OR REPLACE TABLE checks AS
SELECT 'row gap is zero' AS check_name, CASE WHEN n_rows = 0 THEN 'OK' ELSE 'FAIL' END AS status FROM reconciliation WHERE line = 4
UNION ALL SELECT 'GBP gap is zero', CASE WHEN gbp = 0 THEN 'OK' ELSE 'FAIL' END FROM reconciliation WHERE line = 4
UNION ALL SELECT 'row_id unique in delivered', CASE WHEN count(*) = count(DISTINCT row_id) THEN 'OK' ELSE 'FAIL' END FROM delivered
UNION ALL SELECT 'no price <= 0 delivered', CASE WHEN count(*) FILTER (WHERE unit_price <= 0 OR unit_price IS NULL) = 0 THEN 'OK' ELSE 'FAIL' END FROM delivered;
