# Data origin statement

## Source

Chen, D. (2012). Online Retail II [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D. Licence: CC BY 4.0.

Download page: https://archive.ics.uci.edu/dataset/502/online+retail+ii

## Content

Invoice lines of a UK online retailer, 1 December 2009 to 9 December 2011, in one workbook with two sheets ("Year 2009-2010", 525,461 rows; "Year 2010-2011", 541,910 rows). Amounts are in pounds sterling. The file is frozen: its size and SHA-256 are in `source_log.csv`.

## Confidentiality

Public data. No company confidential data is used. Customers appear only as numeric IDs; we publish aggregates only.

## Processing

The workbook is never modified. `prep/run.py` loads it into a staging table and applies the rules in `preparation_rules.md`. Rows rejected or quarantined are listed with their reason.

## Derived data

- Done: line amount (quantity x unit price).
- Planned: invoice type, product flag, unknown-customer member, standard descriptions and country names, customer features and churn flag. This list is updated as they are built.

## Known limits

- The data dates from 2009 to 2011.
- 22.77% of raw rows have no customer ID.
- The last month (December 2011) is partial.
