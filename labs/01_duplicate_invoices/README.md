# Lab 1: Duplicate vendor invoices SAP did not catch

**The question:** which supplier invoices were paid twice, and why did SAP's own duplicate check not stop them?

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/auditdatalab/lakeside_practice_data/blob/main/labs/01_duplicate_invoices/notebook.ipynb)

Click the button to run this lab in your browser. Nothing to install, and you do not need to code.

## How the lab works

| Step | What you do |
|---|---|
| 1. Get the data | One click loads the Lakeside practice tables |
| 2. Run the ready test | One click runs the finished test: findings, largest cases and an Excel file in seconds |
| 3. Read the result | What each sheet shows, and why SAP did not stop these invoices |
| 4. The recipe, and the AI | The eight rules of the test as a prompt ([prompt.md](prompt.md)). Optional: let Gemini write its own version and check it against the answer key |
| 5. Keep the test | Download the script and rerun it next period |

## What the ready test finds

| Finding | Lakeside |
|---|---|
| Potential duplicate cases (groups of matching invoices) | 32, with 65 invoices |
| Cases paid more than once | 24 |
| Amount paid more than once | EUR 197,100.90 |
| Paid cases a simple exact match would have missed | 9 |
| Paid cases at a vendor with SAP's duplicate check off (LFB1 REPRF) | 18 of 24 |
| Exact matches explained and cleared | 419 of 440 (reversals, credit notes, monthly charges) |

Every case is a potential duplicate until it is confirmed with the control owner.

## The result file

The ready test saves lab1_duplicate_invoices.xlsx with four sheets. **Summary** has one row per case, largest amount paid more than once first. **Details** shows the invoices of each case directly below each other, so you can compare them field by field. **Recurring** lists each rent, lease or service contract that quotes the same reference every month, with the result of the rhythm check: the evidence for clearing it. **Reconciliation** accounts for every pair a simple exact match finds, so nothing disappears without a reason.

## Files in this folder

| File | Content |
|---|---|
| README.md | This page |
| notebook.ipynb | The Colab notebook for this lab |
| solution.py | The ready test. Run it on any folder with the five tables: `python solution.py FOLDER` |
| prompt.md | The eight rules of the test as a prompt for an AI assistant, word for word as in the newsletter, with the numbers to expect |
| check.py | The notebook's check box for the AI's own version. The notebook loads it only when you run the check, so the AI never sees the expected numbers |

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
