# Prompt for Lab 1: Duplicate vendor invoices SAP did not catch

Copy everything between the lines into your AI assistant (Gemini in Colab, ChatGPT, Claude, Copilot). Practice data only: never paste your company's data into a public AI tool.

***

Write a Python script (pandas) for Google Colab. The script reads BKPF.csv, BSEG.csv, LFA1.csv, LFB1.csv and LFBK.csv in the folder lakeside_practice_data/INPUTS/ and finds duplicate vendor invoices with these exact rules:
1. Use BSEG lines with KOART = K and BKPF document types KR or RE only.
2. Exclude reversed documents and reversal documents (BKPF field STBLG not empty).
3. Exclude credit notes (SHKZG = S on the vendor line).
4. Clean XBLNR: upper case, remove spaces and punctuation, replace the letter O with 0, remove leading zeros. A cleaned reference without any digit (such as RENT, LEASE or blank) counts as empty.
5. Supplier key: vendors sharing the same LFA1 STCD1 or the same LFBK bank account (BANKS, BANKL, BANKN) get one common key (treat links as transitive).
6. Recurring charges: rent, leases and service contracts often quote the same contract number every month, so they look like duplicates. Group the lines by supplier key, WRBTR, WAERS and cleaned XBLNR (an empty reference counts as a value). A group with BKPF BLDAT dates in 3 or more different calendar months is a recurring charge. Check its rhythm: a month with exactly one invoice is cleared; a month with two or more invoices is an exception, and its invoices form duplicate pairs. Take all lines of recurring charges out of rule 7.
7. For all other lines, a pair is a duplicate if supplier key, WRBTR, WAERS and cleaned XBLNR are equal (an empty reference matches only an empty reference) and the BLDAT dates are at most 90 days apart. Add the exception pairs from rule 6.
8. Mark a pair as paid twice when both lines have a clearing document (AUGBL) whose BKPF document type is a payment (KZ or ZP). Sort paid pairs first. Calculate the excess paid per group of matching invoices, as (number of paid invoices minus 1) times the amount, not per pair.
9. Separately, report the share of active vendor records in LFB1 where REPRF is empty, and how many paid pairs involve such a vendor. Active means LFB1.SPERR is empty, and in LFA1 both SPERR and LOEVM are empty (LFB1 has no LOEVM column).

***

## Check your result

| Check | Expected |
|---|---|
| Cases (groups of matching invoices) in the Summary sheet | 32 |
| Pairs paid twice | 26 |
| Excess paid | EUR 197,100.90 |
| Paid pairs involving a vendor with SAP's duplicate check off (LFB1 REPRF empty) | 20 |
| Real duplicates in the file (the notebook's check box) | 65 of 65, no look alikes |

When the numbers match, save the script: that is your reusable test.
