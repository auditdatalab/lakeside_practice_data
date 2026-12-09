# Using the data

Most people use the Colab notebooks linked on the [front page](README.md). This page is for everyone who wants to work with the tables directly.

## Excel, Power BI or an audit tool (IDEA, Arbutus, ACL)

1. Download the whole dataset as one zip file: **[Download](https://github.com/auditdatalab/lakeside_practice_data/archive/refs/heads/main.zip)** (or on the repository page: Code, Download ZIP). Unzip it.
2. The tables are in the **INPUTS** folder as CSV files.
3. Import them as text. In Excel: Data, From Text/CSV, Transform Data, select all columns, set the data type to **Text**, then change only amount columns (WRBTR, DMBTR) to decimal numbers. Opening a CSV by double click removes the leading zeros from vendor and document numbers, and joins will fail.
4. Read **DATA_DICTIONARY.md** for the meaning of every table and field, and the folder of each test for its rules and expected numbers.

## Python or DuckDB on your own computer

Run these in a terminal inside the unzipped folder:

```
python tests/01_duplicate_invoices/solution.py INPUTS
duckdb < tests/01_duplicate_invoices/solution.sql
python generator/generate.py my_copy
python generator/check_all.py .
```

The first runs the Test 1 reference solution in Python (needs pandas), the second the same test in DuckDB, the third rebuilds the whole dataset from its fixed seed (standard Python only, identical result every time), the fourth checks every planted finding against the answer key.

## What is inside

| Folder or file | Content |
|---|---|
| tests | One folder per test: README, prompt, Colab notebook, reference solution in Python and SQL |
| INPUTS | 23 tables as CSV: T001, SKA1, SKAT, LFA1, LFB1, LFBK, TIBAN, EKKO, EKPO, EKBE, BKPF, BSEG, BSIK, BSAK, REGUH, REGUP, CDHDR, CDPOS, PA0001, PA0002, PA0009, ANLA, CLOSE_CALENDAR |
| DATA_DICTIONARY.md | Plain English description of every table and field. Paste it into your AI assistant together with your question |
| ANSWER_KEY | Every planted case by document number and the expected result of each test. Try first, then look |
| generator | The scripts that build the dataset and check every planted finding |
| PROVENANCE.md | How and from what the dataset was made |
| REALISM_NOTES.md | Where the data is simpler than a real SAP system |
| generator/make_raw.py | Creates the same tables as SE16N style text downloads, for practising data cleaning |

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

No real company, person or system was used. Table and field names follow SAP's public documentation.
