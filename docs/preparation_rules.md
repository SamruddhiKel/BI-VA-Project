# Preparation rules

Source: `online_retail_II.xlsx`, sheets "Year 2009-2010" and "Year 2010-2011". The raw data is never modified. Code: `prep/01_rules.sql`, which reads the staging table `stg_raw_lines`.

Each row gets at most one reason, assigned in the order R1 to R5.

| Rule | What it matches | Decision | Why | Rows | GBP |
| --- | --- | --- | --- | --- | --- |
| R1 | Sheet 2 rows inside the period sheet 1 already covers (1 to 9 Dec 2010) | Reject | The two sheets hold identical rows for this window | 22,523 | 377,488.45 |
| R2 | Second and later copies of an identical line | Quarantine | May be an error or a real repeat; there is no line number to tell | 11,812 | 54,228.42 |
| R3 | Negative price | Quarantine | Bad-debt adjustments, not sales | 5 | -158,676.14 |
| R4 | Price equal to 0 | Quarantine | No sale value | 6,014 | 0.00 |
| R5 | Missing price | Quarantine | Guard for future batches; a missing price would otherwise pass R3 and R4 | 0 | 0.00 |

## Reconciliation

| Item | Rows | GBP |
| --- | --- | --- |
| Rows read | 1,067,371 | 19,287,250.57 |
| Rows set aside | 40,354 | 273,040.73 |
| Rows delivered | 1,027,017 | 19,014,209.84 |
| Gap | 0 | 0.00 |

## Kept in the delivered rows (flags and fixes still to build)

- Missing customer ID: keep, map to an "Unknown customer" member.
- Non-product stock codes (postage, fees, adjustments): keep, flag `is_product = false`.
- Cancellations (invoice starts with C): keep, give them an invoice type.
- Product descriptions and country names: standardise with mapping tables.

## Open question

Should R2 stay as quarantine, or should identical lines be kept as real repeat purchases?
