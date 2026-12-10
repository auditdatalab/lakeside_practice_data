# Prompt for Lab 1: Duplicate vendor invoices SAP did not catch

Copy everything between the lines into your AI assistant (Gemini in Colab, ChatGPT, Claude, Copilot). Practice data only: never paste your company's data into a public AI tool.

***

Write a Python script (pandas) for Google Colab. The CSV files are in the folder lakeside_practice_data/INPUTS/. Read every column as text, and convert only WRBTR to a number. The script reads BKPF.csv, BSEG.csv, LFA1.csv, LFB1.csv and LFBK.csv and finds duplicate vendor invoices with these exact rules:
1. Use BSEG lines with KOART = K and BKPF document types KR or RE only.
2. Exclude reversed documents and reversal documents (BKPF field STBLG not empty).
3. Exclude credit notes (SHKZG = S on the vendor line).
4. Clean XBLNR: upper case, remove spaces and punctuation, replace the letter O with 0, remove leading zeros. Set aside lines where the cleaned XBLNR is empty or contains no digits, and report them separately.
5. Supplier key: vendors sharing the same LFA1 STCD1 or the same LFBK bank account (BANKS, BANKL, BANKN) get one common key (treat links as transitive).
6. A pair is a duplicate if supplier key, WRBTR, WAERS and cleaned XBLNR are equal and the BKPF BLDAT dates are at most 90 days apart.
7. Mark a pair as paid twice when both lines have a clearing document (AUGBL) whose BKPF document type is a payment (KZ or ZP). Sort paid pairs first. Calculate the excess paid per group of matching invoices, as (number of paid invoices minus 1) times the amount, not per pair.
8. Separately, report the share of active vendor records in LFB1 where REPRF is empty, and how many paid pairs involve such a vendor. Active means LFB1.SPERR is empty, and in LFA1 both SPERR and LOEVM are empty (LFB1 has no LOEVM column).
Print the number of rows read from each file, and the number of pairs after each step. Then save duplicates.xlsx with two sheets. Summary: one row per case, where a case is a group of matching invoices (a case can have more than two invoices); show the vendors, cleaned reference, amount, currency, number of invoices, number paid and excess paid, largest excess first. Details: one row per invoice, with the invoices of each case directly below each other, showing case number, BUKRS, LIFNR, vendor name (LFA1 NAME1), BELNR, BLART, BLDAT, CPUDT, USNAM, XBLNR as stored, cleaned XBLNR, WRBTR, WAERS, AUGBL, the document type of AUGBL and LFB1 REPRF. In both sheets make the header row bold white text on terracotta (#C4613A), freeze it, add filters, and shade every other case in light peach (#F3E6DF) so the cases are easy to tell apart.

***

## Check your result

| Check | Expected |
|---|---|
| Rows read from BKPF and BSEG | 55,521 and 165,440 |
| Duplicate pairs after all rules | 31 |
| Cases (groups of matching invoices) in the Summary sheet | 29 |
| Pairs paid twice | 24 |
| Excess paid | EUR 186,400.00 |
| Active vendor records without REPRF | 38.1% |
| Paid pairs involving such a vendor | 19 |

If you get fewer than 24 paid pairs, look at rule 5 first. If the count is right but the amount is too high, the script added up pairs instead of invoices (rule 7). When the numbers match, save the script: that is your reusable test.
