# Retail Retention BI

BI and Visual Analytics final project, CSDS M2 INT, ESILV 2026-2027.

**Decision question:** the marketing manager decides each month which customer segments receive a retention offer, to reduce churn and protect revenue.

**Data:** [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), UCI Machine Learning Repository, CC BY 4.0. Amounts are in pounds sterling.

**Tools:** DuckDB (preparation and star schema), Python, Tableau Public (dashboard).

## Setup

1. Install Python 3.11 or newer, clone the repository and go into its folder.
2. Create a virtual environment and install the packages:

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Download the dataset from the UCI page above, unzip it, and save the workbook as `data/raw/online_retail_II.xlsx`.

## Status

The preparation pipeline is added in the next pull requests. Run instructions and control figures will be added here with it.

## Folder layout

| Folder | Content | In Git |
| --- | --- | --- |
| `prep/` | SQL and Python preparation steps | Yes |
| `docs/` | Team plan, rules, data origin | Yes |
| `data/raw/` | The source workbook, never modified | No |
| `data/out/` | Generated database and files | No |

## Ground rules

- Never commit data files, passwords or tokens.
- Do not add course handouts or exercise sheets to the repository.
