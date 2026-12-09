# Lakeside practice data: a free SAP style dataset for audit analytics

**By [Audit Data Lab](https://auditdatalab.com). Fully invented data, free to use.**

A realistic practice dataset shaped like an SAP extract, for internal auditors who want to learn data analytics on safe data. One fictional manufacturer, Lakeside Components Group, three company codes (Germany, Poland, UK), fiscal year 2025. Nine kinds of audit findings are hidden in it, together with harmless look alikes, and an answer key lets you check your own results.

No real company, person or system was used. Table and field names follow SAP's public documentation.

> Practice data only. Never paste your company's data into a public AI tool; follow your organisation's AI policy.

## Analytics with AI: one audit test per issue

Every Audit Data Lab issue is one audit test on this dataset, in five steps: **Question, Prompt, Script, Check, Finding.** You bring the audit question and the rules, the AI writes the code, the notebook checks the answer. You don't need to code. You need to know the right questions, and how to check the answers.

| Issue | Question | Do it in your browser |
|---|---|---|
| [1. Duplicate vendor invoices](issues/01_duplicate_invoices/) | Which supplier invoices were paid twice, and why did SAP's own check not stop them? | [Open in Colab](https://colab.research.google.com/github/auditdatalab/lakeside_practice_data/blob/main/issues/01_duplicate_invoices/notebook.ipynb) |

A new issue every two weeks, free at **[auditdatalab.com](https://auditdatalab.com)**. Each issue gets its own folder under [issues](issues/) with the prompt, the notebook, the expected numbers and a reference solution.

## Choose how you want to work

### Option 1: in your browser, nothing to install (recommended to start)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/auditdatalab/lakeside_practice_data/blob/main/start_here.ipynb)

New here? Click the button. Google Colab opens the **Start here** notebook: it downloads the data, gives you a short tour of the tables and explains the five steps. Sign in with any Google account and run the boxes one by one. Then open the notebook of any issue from the table above.

### Option 2: Excel, Power BI or your audit tool (IDEA, Arbutus, ACL)

1. Download **[lakeside_practice_data.zip](../../releases/latest/download/lakeside_practice_data.zip)** (about 8 MB) and unzip it.
2. The tables are in the **INPUTS** folder as CSV files.
3. Import them as text. In Excel: Data, From Text/CSV, Transform Data, select all columns, set the data type to **Text**, then change only amount columns (WRBTR, DMBTR) to decimal numbers. Opening a CSV by double click removes the leading zeros from vendor and document numbers, and joins will fail.
4. Read **DATA_DICTIONARY.md** to see what every table and field means, and the issue folder for the rules of each test.

### Option 3: Python or DuckDB on your own computer (for people who code)

Run these in a terminal (Windows: Command Prompt or PowerShell; Mac: Terminal), inside the unzipped folder. They do not work in a Colab cell as typed.

```
python issues/01_duplicate_invoices/solution.py INPUTS
duckdb < issues/01_duplicate_invoices/solution.sql
python generator/generate.py my_copy
python generator/check_all.py .
```

The first runs the issue 1 reference solution in Python (needs pandas), the second the same test in DuckDB, the third rebuilds the whole dataset from its fixed seed (standard Python only, identical result every time), the fourth checks every planted finding against the answer key.

## What is inside

| Folder or file | Content |
|---|---|
| start_here.ipynb | Lesson 0 in Colab: get the data, tour the tables, learn the five steps |
| issues | One folder per newsletter issue: README, prompt, Colab notebook, reference solution in Python and SQL |
| INPUTS | 23 tables as CSV: T001, SKA1, SKAT, LFA1, LFB1, LFBK, TIBAN, EKKO, EKPO, EKBE, BKPF, BSEG, BSIK, BSAK, REGUH, REGUP, CDHDR, CDPOS, PA0001, PA0002, PA0009, ANLA, CLOSE_CALENDAR |
| DATA_DICTIONARY.md | Plain English description of every table and field. Paste it into your AI assistant together with your question |
| ANSWER_KEY | Every planted case by document number and the expected result of each test. Try first, then look |
| generator | The scripts that build the dataset and check every planted finding |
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
