# Test 1: Duplicate vendor invoices

**The question:** which supplier invoices were paid twice, and why did SAP's own duplicate check not stop them?

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/auditdatalab/lakeside_practice_data/blob/main/tests/01_duplicate_invoices/notebook.ipynb)

Click the button to run this test with AI in your browser. Nothing to install, and you do not need to code.

## The five steps

| Step | Where |
|---|---|
| 1. Question | Above, and in the newsletter: why the standard check misses these cases |
| 2. Prompt | [prompt.md](prompt.md): the exact instructions you give the AI |
| 3. Script | The AI writes it for you in the [notebook](notebook.ipynb) |
| 4. Check | The notebook compares the AI's result with the answer key |
| 5. Finding | The observation write up and the management pushback come with the newsletter at [auditdatalab.com](https://auditdatalab.com) |

## The numbers you should get

| Check | Expected |
|---|---|
| Rows read from BKPF and BSEG | 55,521 and 165,440 |
| Naive exact match pairs (what a simple comparison shows) | 412 |
| Duplicate pairs after all rules | 31 |
| Cases (groups of matching invoices) | 29 |
| Pairs paid twice | 24 |
| Excess paid | EUR 186,400.00 |
| Active vendor records without REPRF | 38.1% |
| Paid pairs involving such a vendor | 19 |

## The result file

The script saves duplicates.xlsx with two sheets. **Summary** has one row per case (a group of matching invoices, sometimes more than two), largest excess payment first. **Details** shows the invoices of each case directly below each other, so you can compare them field by field.

## Files in this folder

| File | Content |
|---|---|
| README.md | This page |
| prompt.md | The prompt, word for word as in the newsletter |
| notebook.ipynb | The Colab notebook for this test: prompt, AI run, what went wrong, check |
| solution.py | Reference solution in Python, if your numbers differ and you want to see where |
| solution.sql | The same reference solution in DuckDB SQL |

Run the reference solution on your own computer, from the dataset folder: `python tests/01_duplicate_invoices/solution.py INPUTS` or `duckdb < tests/01_duplicate_invoices/solution.sql`

## On your own SAP

To run the same test at work, extract these tables from SAP (for example with SE16N, filtered on your company codes and fiscal year) and save them as text files:

| Table | Fields used |
|---|---|
| BKPF | BUKRS, BELNR, GJAHR, BLART, BLDAT, CPUDT, USNAM, XBLNR, WAERS, STBLG |
| BSEG | BUKRS, BELNR, GJAHR, KOART, LIFNR, SHKZG, WRBTR, AUGBL |
| LFA1 | LIFNR, NAME1, STCD1, SPERR, LOEVM |
| LFB1 | LIFNR, BUKRS, REPRF, SPERR |
| LFBK | LIFNR, BANKS, BANKL, BANKN |

**Expect more work on real data.** Lakeside is small: about 55,000 documents with 165,000 lines. A real company can have millions of lines in BKPF and BSEG, and in BSIK and BSAK too. Getting the data out and cleaning it usually takes most of the time of a test (surveys of data analysts put it at roughly half to 80%), and the script can run for minutes or hours instead of seconds. For very large tables, extract by company code or by period.

Run the AI's script where your organisation allows company data. Never paste company data into a public AI tool.

## Challenge

In the practice dataset, one invoice was paid three times, not twice. Can you find it? Try first, then check the answer key (case A01_01).

Practice data only. Never paste your company's data into a public AI tool.
