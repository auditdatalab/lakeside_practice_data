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
| Cases (groups of matching invoices) | 32 |
| Cases paid more than once | 24 |
| Amount paid more than once | EUR 197,100.90 |
| Real duplicates in the file (the notebook's check box) | 65 of 65, no look alikes |
| Paid cases involving a vendor with SAP's duplicate check off | 18 of 24 |

For comparison: a simple exact match (same company code, vendor, amount and reference) finds 440 pairs, mostly reversals, credit notes and monthly rent or lease invoices. The eight rules in the prompt turn that into 32 cases worth a look.

## The result file

The AI saves duplicates.xlsx with one row per invoice and its case number, so the invoices of each case sit directly below each other and you can compare them field by field. The notebook's check box then makes the file easy to read (coloured header, filters, cases shaded in turn). The reference solution adds a **Reconciliation** sheet that explains every one of the 440 exact match pairs (reversal, credit note, recurring charge with one invoice per month) or reports it, so nothing disappears without a reason, and a **Recurring** sheet with the evidence for each recurring charge it cleared.

## Files in this folder

| File | Content |
|---|---|
| README.md | This page |
| prompt.md | The prompt, word for word as in the newsletter |
| technical_note.md | The technical specification (programming detail, speed and Excel layout) that the notebook's Copy button adds below the prompt for the AI |
| notebook.ipynb | The Colab notebook for this lab: prompt, AI run, what went wrong, check |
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
