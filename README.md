# Lakeside practice data: a free SAP style dataset for audit analytics

**By [Audit Data Lab](https://auditdatalab.com). Fully invented data, free to use.**

A realistic practice dataset shaped like an SAP extract, for internal auditors who want to learn data analytics on safe data. One fictional manufacturer, Lakeside Components Group, three company codes (Germany, Poland, UK), fiscal year 2025. Nine kinds of audit findings are hidden in it, together with harmless look alikes, and an answer key lets you check your own results.

No real company, person or system was used. Table and field names follow SAP's public documentation.

> Practice data only. Never paste your company's data into a public AI tool; follow your organisation's AI policy.

## Choose how you want to work

### Option 1: in your browser, nothing to install (recommended to start)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/auditdatalab/lakeside_practice_data/blob/main/start_here.ipynb)

Click the button. Google Colab opens the **Start here** notebook. Sign in with any Google account and run the boxes one by one. The notebook downloads the data, gives you the prompt from Audit Data Lab issue 1, lets the AI write the test for you, and then checks the AI's answer against the answer key. That is the whole method: **you bring the audit question and the rules, the AI writes the code, you check the answer.**

### Option 2: Excel, Power BI or your audit tool (IDEA, Arbutus, ACL)

1. Download **[lakeside_practice_data.zip](../../releases/latest/download/lakeside_practice_data.zip)** (about 8 MB) and unzip it.
2. The tables are in the **INPUTS** folder as CSV files.
3. Import them as text. In Excel: Data, From Text/CSV, Transform Data, select all columns, set the data type to **Text**, then change only amount columns (WRBTR, DMBTR) to decimal numbers. Opening a CSV by double click removes the leading zeros from vendor and document numbers, and joins will fail.
4. Read **DATA_DICTIONARY.md** to see what every table and field means.

### Option 3: Python or DuckDB on your own computer (for people who code)

Run these in a terminal (Windows: Command Prompt or PowerShell; Mac: Terminal), inside the unzipped folder. They do not work in a Colab cell as typed.

```
python reference_tests/duplicate_invoices.py INPUTS
duckdb < reference_tests/duplicate_invoices.sql
python generator/generate.py my_copy
```

The first runs the issue 1 test in Python (needs pandas), the second the same test in DuckDB, the third rebuilds the whole dataset from its fixed seed (standard Python only, identical result every time).

## What is inside

| Folder or file | Content |
|---|---|
| start_here.ipynb | The Colab notebook from option 1 |
| prompts | The prompt for each Audit Data Lab issue, with the numbers you should get |
| INPUTS | 23 tables as CSV: T001, SKA1, SKAT, LFA1, LFB1, LFBK, TIBAN, EKKO, EKPO, EKBE, BKPF, BSEG, BSIK, BSAK, REGUH, REGUP, CDHDR, CDPOS, PA0001, PA0002, PA0009, ANLA, CLOSE_CALENDAR |
| DATA_DICTIONARY.md | Plain English description of every table and field. Paste it into your AI assistant together with your question |
| ANSWER_KEY | Every planted case by document number and the expected result of each test. Try first, then look |
| reference_tests | Reference solution for the duplicate invoice test (Python and DuckDB SQL) and a script that checks all planted findings |
| generator | The script that builds the dataset |
| PROVENANCE.md | How and from what the dataset was made |
| REALISM_NOTES.md | Where the data is simpler than a real SAP system |
| RAW_SE16N (zip only) | The same tables as SE16N style text downloads, for practising data cleaning |

Size: 634 vendors, 12,000 purchase orders, 11,675 goods receipts, 25,041 vendor invoices, 13,432 payments, 55,521 accounting documents with 165,440 lines, 400 employees, 1,500 fixed assets.

## The hidden findings

1. Duplicate vendor invoices
2. Manual journals entered after the period was closed
3. Invoices clustered just under an approval limit
4. Invoices paid although the goods were never (fully) received
5. Vendors sharing a bank account with an employee
6. A vendor's bank account switched just before a payment run and switched back right after it
7. Invoices dated before their purchase order
8. A dormant vendor reactivated with a bank change and a large payment
9. A vendor created and invoiced by the same user

Each comes with legitimate look alikes (recurring rent, reversals, down payments, service orders without goods receipt, permanent bank changes, year end adjustments, employee vendors), because telling a finding from a false positive is the real skill.

## Get one tested finding every two weeks

Each Audit Data Lab issue takes one test, runs it on this dataset, sorts real findings from false positives and gives you the write up. Free at **[auditdatalab.com](https://auditdatalab.com)**.

## Licence

Data and documentation: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code: MIT (see LICENSE). Please credit "Lakeside practice data by Audit Data Lab" when you use it in training material.

*Educational material, not professional advice for any specific organisation.*
