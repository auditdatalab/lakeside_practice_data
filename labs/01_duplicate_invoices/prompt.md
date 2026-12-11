# Prompt for Lab 1: Duplicate vendor invoices SAP did not catch

Copy everything between the lines into your AI assistant (Gemini in Colab, ChatGPT, Claude, Copilot). Practice data only: never paste your company's data into a public AI tool.

***

Write a Python script for Google Colab that finds duplicate vendor invoices in the SAP tables in the folder lakeside_practice_data/INPUTS/ (BKPF, BSEG, LFA1, LFB1, LFBK). Read every column as text.

1. Use vendor invoices only: BSEG vendor lines (KOART K) on documents of type KR or RE.
2. Leave out reversed documents and their reversals (BKPF STBLG filled) and credit notes (SHKZG S).
3. Compare references (XBLNR) after cleaning them: ignore case, spaces, punctuation and leading zeros, and read the letter O as a zero.
4. Treat vendor accounts that share a tax number (LFA1 STCD1) or a bank account (LFBK BANKS, BANKL, BANKN) as one supplier.
5. Duplicates are invoices with the same supplier, amount (WRBTR), currency and cleaned reference, dated (BLDAT) at most 90 days apart. A case is a group of such invoices.
6. Rent, leases and service contracts quote the same reference every month. When the same charge appears in 3 or more months, that is normal: report only a month in which it was charged twice.
7. An invoice is paid when its clearing document (AUGBL) is a payment (document type KZ or ZP).
8. Save the cases to duplicates.xlsx, one row per invoice with its case number, and show for each vendor whether SAP's duplicate check is switched on (LFB1 REPRF). Print the number of cases, how many were paid more than once, and the amount paid more than once.

***

## Technical notes for the AI

The notebook adds these lines below the prompt when you copy it. You don't need to read them.

***

Technical notes: keep the script fast, it must finish in under 30 seconds. Build the matches with merges and groupby, not with loops over rows or groups. Write the script yourself and read only the five CSV files.

***

## Check your result

| Check | Expected |
|---|---|
| Cases (groups of matching invoices) | 32 |
| Cases paid more than once | 24 |
| Amount paid more than once | EUR 197,100.90 |
| Real duplicates in the file (the notebook's check box) | 65 of 65, no look alikes |
| Paid cases involving a vendor with SAP's duplicate check off | 18 of 24 |

When the numbers match, save the script: that is your reusable test.
