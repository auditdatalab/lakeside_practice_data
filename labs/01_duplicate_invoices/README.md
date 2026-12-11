# Lab 1: Duplicate vendor invoices SAP did not catch

**The question:** which supplier invoices were paid twice, and why did SAP's own duplicate check not stop them?

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/auditdatalab/lakeside_practice_data/blob/main/labs/01_duplicate_invoices/notebook.ipynb)

Click the button to run this lab in your browser. Nothing to install, and you do not need to code.

## How the lab works

| Step | What you do |
|---|---|
| 1. Get the data | One click loads the Lakeside practice tables |
| 2. Run the ready test | One click shows every duplicate and why SAP's own check did not stop it, and saves an Excel file |
| 3. Read the result from the generated Excel file | Summary and Details sheets, and the gap in SAP's standard check |
| 4. The recipe | The eight rules of the test as a prompt ([prompt.md](prompt.md)), and what free AI produced from the same rules: what an auditor's check catches |
| 5. Ask AI about your result | Five starter questions for Gemini on the Excel file, with answers to check against, then ask your own |

## What the ready test finds

SAP's own duplicate check compares company code, vendor, currency, invoice date and reference, typed exactly the same, and only for vendors where the check is switched on (LFB1 REPRF). The ready test finds what slips through.

| Finding | Lakeside |
|---|---|
| Potential duplicate cases (groups of matching invoices) | 32, with 65 invoices |
| Cases paid more than once | 24, EUR 197,100.90 paid too much |
| Cases posted twice, not paid twice | 8: 2 still open and not blocked, 3 on payment block, 3 already corrected with a supplier credit note |
| Cases SAP would have caught, but its check is switched off for the vendor | 7, EUR 61,510.99 |
| Cases that slip through SAP's check even when it is switched on | 25, EUR 135,589.91 |
| Of these, the invoice date differs | 25 |
| Of these, the reference is typed differently | 8 |
| Of these, the same supplier has two vendor accounts | 6 |

A case can have more than one reason. Every case is a potential duplicate until it is confirmed with the control owner.

## The result file

The ready test saves lab1_duplicate_invoices.xlsx with two sheets. **Summary** has one row per case: the 24 cases paid more than once first, largest amount first, then the 8 cases posted twice but not paid twice, with what to do about each. It shows whether SAP's duplicate check is on for the vendor and why SAP did not stop the case, in one sentence. **Details** shows the invoices of each case directly below each other; its first columns are exactly the fields SAP's check compares, so you see at a glance what differs, and the column THIS INVOICE says whether each invoice was paid, is on payment block, is still open or was cleared with a credit note.

## Files in this folder

| File | Content |
|---|---|
| README.md | This page |
| notebook.ipynb | The Colab notebook for this lab |
| solution.py | The ready test, with its settings (date window, recurring months) at the top |
| prompt.md | The eight rules of the test as a prompt for an AI assistant, word for word as in the newsletter, with the numbers to expect |
| step3_sheets.png, step4_ai_run.png, step4_mistakes.png | Images used in the notebook |
| answers.json | Answers to the five starter questions of Step 5 |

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
