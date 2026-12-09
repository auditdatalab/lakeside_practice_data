# Issue 1: duplicate vendor invoices

**The question:** which supplier invoices were paid twice, and why did SAP's own duplicate check not stop them?

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/auditdatalab/lakeside_practice_data/blob/main/issues/01_duplicate_invoices/notebook.ipynb)

Click the button to do this issue in your browser. Nothing to install, and you do not need to code.

## The five steps

| Step | Where |
|---|---|
| 1. Question | Above, and in the newsletter issue: why the standard check misses these cases |
| 2. Prompt | [prompt.md](prompt.md): the exact instructions you give the AI |
| 3. Script | The AI writes it for you in the [notebook](notebook.ipynb) |
| 4. Check | The notebook compares the AI's result with the answer key |
| 5. Finding | The observation write up and the management pushback are in the newsletter issue at [auditdatalab.com](https://auditdatalab.com) |

## The numbers you should get

| Check | Expected |
|---|---|
| Naive exact match pairs (what a simple comparison shows) | 412 |
| Duplicate pairs after all rules | 31 |
| Pairs paid twice | 24 |
| Excess paid | EUR 186,400.00 |
| Active vendor records without REPRF | 38.1% |
| Paid pairs involving such a vendor | 19 |

## Files in this folder

| File | Content |
|---|---|
| README.md | This page |
| prompt.md | The prompt, word for word as in the newsletter issue |
| notebook.ipynb | The Colab notebook for this issue: prompt, run, check |
| solution.py | Reference solution in Python, if your numbers differ and you want to see where |
| solution.sql | The same reference solution in DuckDB SQL |

Run the reference solution on your own computer, from the dataset folder: `python issues/01_duplicate_invoices/solution.py INPUTS` or `duckdb < issues/01_duplicate_invoices/solution.sql`

## Challenge

In the practice dataset, one invoice was paid three times, not twice. Can you find it? Try first, then check the answer key (case A01_01).

Practice data only. Never paste your company's data into a public AI tool.
