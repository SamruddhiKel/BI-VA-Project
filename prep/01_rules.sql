-- S2: type the staging data (stg_raw_lines is never modified)
CREATE OR REPLACE VIEW v_typed AS
SELECT row_id, sheet, invoice, stock_code, description, customer_id, country,
       CAST(quantity AS BIGINT)        AS qty,
       CAST(price AS DECIMAL(18,6))    AS unit_price,
       CAST(invoice_date AS TIMESTAMP) AS invoice_ts,
       qty * unit_price                AS amount
FROM stg_raw_lines;

-- S3 (R1): sheet 2 rows inside the window already covered by sheet 1
CREATE OR REPLACE TABLE r1 AS
SELECT row_id FROM v_typed
WHERE sheet = 'Year 2010-2011'
  AND invoice_ts <= (SELECT max(invoice_ts) FROM v_typed WHERE sheet = 'Year 2009-2010');

-- S4 (R2): later copies of identical lines among the rows left after R1
CREATE OR REPLACE TABLE r2 AS
SELECT row_id FROM v_typed t
WHERE NOT EXISTS (SELECT 1 FROM r1 WHERE r1.row_id = t.row_id)
QUALIFY row_number() OVER (PARTITION BY invoice, stock_code, description, qty, invoice_ts,
                                        unit_price, customer_id, country ORDER BY row_id) > 1;

-- S5, S6 (R3, R4, R5) and one reason per row, in rule order
CREATE OR REPLACE TABLE classified AS
SELECT t.*,
       CASE WHEN r1.row_id IS NOT NULL THEN 'R1_overlap_reject'
            WHEN r2.row_id IS NOT NULL THEN 'R2_duplicate_quarantine'
            WHEN unit_price < 0             THEN 'R3_negative_price_quarantine'
            WHEN unit_price = 0             THEN 'R4_zero_price_quarantine'
            WHEN unit_price IS NULL    THEN 'R5_null_price_quarantine'
       END AS reason
FROM v_typed t LEFT JOIN r1 USING (row_id) LEFT JOIN r2 USING (row_id);

CREATE OR REPLACE TABLE rows_set_aside AS
SELECT * FROM classified WHERE reason IS NOT NULL ORDER BY row_id;
CREATE OR REPLACE TABLE delivered AS
SELECT * EXCLUDE (reason) FROM classified WHERE reason IS NULL ORDER BY row_id;
