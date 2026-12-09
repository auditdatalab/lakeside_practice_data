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

To run the same test at work you need five tables, for example from SE16N (filter on your company codes and fiscal year):

| Table | Fields used |
|---|---|
| BKPF | BUKRS, BELNR, GJAHR, BLART, BLDAT, XBLNR, WAERS, STBLG |
| BSEG | BUKRS, BELNR, GJAHR, KOART, LIFNR, SHKZG, WRBTR, AUGBL |
| LFA1 | LIFNR, STCD1, SPERR, LOEVM |
| LFB1 | LIFNR, BUKRS, REPRF, SPERR |
| LFBK | LIFNR, BANKS, BANKL, BANKN |

Real data has its own surprises (document types, date formats, very large BSEG tables). Only use an AI tool your organisation has approved for company data.

## Challenge

In the practice dataset, one invoice was paid three times, not twice. Can you find it? Try first, then check the answer key (case A01_01).

Practice data only. Never paste your company's data into a public AI tool.
