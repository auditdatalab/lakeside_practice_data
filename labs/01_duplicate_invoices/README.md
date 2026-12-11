# Lab 1: Duplicate vendor invoices SAP did not catch

**The question:** which supplier invoices were paid twice, and why did SAP's own duplicate check not stop them?

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/auditdatalab/lakeside_practice_data/blob/main/labs/01_duplicate_invoices/notebook.ipynb)

Click the button to run this lab with AI in your browser. Nothing to install, and you do not need to code.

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
| Cases (groups of matching invoices) in the Summary sheet | 32 |
| Pairs paid twice | 26 |
| Excess paid | EUR 197,100.90 |
| Paid pairs involving a vendor with SAP's duplicate check off (LFB1 REPRF empty) | 20 |
| Real duplicates in the file (the notebook's check box) | 65 of 65, no look alikes |

For comparison: a simple exact match (same company code, vendor, amount and reference) finds 440 pairs, mostly reversals, credit notes and monthly rent or lease invoices. The nine rules in the prompt turn that into 32 cases worth a look.

## The result file

The script saves duplicates.xlsx with four sheets. **Reconciliation** accounts for every pair the naive test finds: each one is explained (reversal, credit note, recurring charge with one invoice per month) or reported, so nothing disappears without a reason. **Summary** has one row per case (a group of matching invoices, sometimes more than two), largest excess payment first. **Details** shows the invoices of each case directly below each other, so you can compare them field by field. **Recurring** lists each recurring charge with its months and the result of the rhythm check: the evidence for clearing it.

## Files in this folder

| File | Content |
|---|---|
| README.md | This page |
| prompt.md | The prompt, word for word as in the newsletter |
| technical_note.md | The technical instructions (speed, reconciliation, Excel layout, check block) that the notebook's Copy button adds below the prompt for the AI |
| notebook.ipynb | The Colab notebook for this lab: prompt, AI run, what went wrong, check |
| check.py | The notebook's check box. The notebook loads it only when you run the check, so the AI never sees the expected numbers |
| solution.py | Reference solution in Python, if your numbers differ and you want to see where |

Run the reference solution on your own computer, from the dataset folder: `python labs/01_duplicate_invoices/solution.py INPUTS`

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
