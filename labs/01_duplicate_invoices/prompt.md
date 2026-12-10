# Prompt for Lab 1: Duplicate vendor invoices SAP did not catch

Copy everything between the lines into your AI assistant (Gemini in Colab, ChatGPT, Claude, Copilot). Practice data only: never paste your company's data into a public AI tool.

***

Write a Python script (pandas) for Google Colab. The CSV files are in the folder lakeside_practice_data/INPUTS/. Read every column as text, and convert only WRBTR to a number. Write the script yourself: do not run, import or copy any other script or file in this session, and read only these five CSV files. The script reads BKPF.csv, BSEG.csv, LFA1.csv, LFB1.csv and LFBK.csv and finds duplicate vendor invoices with these exact rules:
1. Use BSEG lines with KOART = K and BKPF document types KR or RE only.
2. Exclude reversed documents and reversal documents (BKPF field STBLG not empty).
3. Exclude credit notes (SHKZG = S on the vendor line).
4. Clean XBLNR: upper case, remove spaces and punctuation, replace the letter O with 0, remove leading zeros. A cleaned reference without any digit (such as RENT, LEASE or blank) counts as empty.
5. Supplier key: vendors sharing the same LFA1 STCD1 or the same LFBK bank account (BANKS, BANKL, BANKN) get one common key (treat links as transitive).
6. Recurring charges: rent, leases and service contracts often quote the same contract number every month, so they look like duplicates. Group the lines by supplier key, WRBTR, WAERS and cleaned XBLNR (an empty reference counts as a value). A group with BKPF BLDAT dates in 3 or more different calendar months is a recurring charge. Check its rhythm: a month with exactly one invoice is cleared; a month with two or more invoices is an exception, and its invoices form duplicate pairs. Take all lines of recurring charges out of rule 7.
7. For all other lines, a pair is a duplicate if supplier key, WRBTR, WAERS and cleaned XBLNR are equal (an empty reference matches only an empty reference) and the BLDAT dates are at most 90 days apart. Add the exception pairs from rule 6.
8. Mark a pair as paid twice when both lines have a clearing document (AUGBL) whose BKPF document type is a payment (KZ or ZP). Sort paid pairs first. Calculate the excess paid per group of matching invoices, as (number of paid invoices minus 1) times the amount, not per pair.
9. Separately, report the share of active vendor records in LFB1 where REPRF is empty, and how many paid pairs involve such a vendor. Active means LFB1.SPERR is empty, and in LFA1 both SPERR and LOEVM are empty (LFB1 has no LOEVM column).

Speed matters: the whole script must finish in under 30 seconds. Build pairs with a self merge of the lines on the key columns and then filter the merged table. Use groupby with transform or agg for counts per group, and merges for lookups such as the document type of AUGBL. Never write a Python loop over groupby groups, pairs or rows, and never use iterrows, itertuples, to_dict("records") or apply with axis=1.

Account for every pair, so that nothing disappears without a reason. Run the naive test as well: pairs of rule 1 lines with equal BUKRS, LIFNR, WRBTR, WAERS and XBLNR as stored. Give each naive pair exactly one reason, checked in this order: reversed or reversal document, credit note, recurring charge cleared, recurring charge exception, invoice dates more than 90 days apart, duplicate. Then count the duplicate pairs the naive test missed. The reasons must add up to the naive total, and exceptions plus duplicates plus missed pairs must equal the duplicate pairs reported.

Write the whole script as one single code cell. In Colab, put it in the empty cell labelled "Your AI's script goes here", and do not add, split, change or delete any other cell; if you fix an error, rewrite that same cell. Print the number of rows read from each file, the count after each rule, and the reconciliation. Then save duplicates.xlsx with four sheets. Reconciliation: the naive total, each reason with its number of pairs, the missed pairs and the duplicate pairs reported. Summary: one row per case, where a case is a group of matching invoices (a case can have more than two invoices); show the type (Duplicate invoice or Recurring charge posted twice), vendors, cleaned reference, amount, currency, number of invoices, number paid and excess paid, largest excess first. Details: one row per invoice, with the invoices of each case directly below each other, showing case number, type, BUKRS, LIFNR, vendor name (LFA1 NAME1), BELNR, BLART, BLDAT, CPUDT, USNAM, XBLNR as stored, cleaned XBLNR, WRBTR, WAERS, AUGBL, the document type of AUGBL and LFB1 REPRF. Recurring: one row per recurring charge with vendors, XBLNR as stored, cleaned XBLNR, amount, currency, first and last month, number of months, number of invoices, months posted twice and the result (Cleared, or Exception). In all sheets make the header row bold white text on terracotta (#C4613A), freeze it, add filters, and shade every other row or case in light peach (#F3E6DF) so they are easy to tell apart.

Finish by printing a block titled "Check your result" with exactly these 9 lines, in this order: Rows read from BKPF and BSEG; Naive test: exact match pairs; Recurring charges (how many, of which cleared and with a month posted twice); Duplicate pairs after all rules; Cases in the Summary sheet; Pairs paid twice; Excess paid (per currency); Active vendor records without REPRF; Paid pairs involving such a vendor.

***

## Check your result

| Check | Expected |
|---|---|
| Rows read from BKPF and BSEG | 55,524 and 165,449 |
| Naive test: exact match pairs | 440 |
| Recurring charges | 9, of which 6 cleared and 3 with a month posted twice |
| Duplicate pairs after all rules | 34 |
| Cases (groups of matching invoices) in the Summary sheet | 32 |
| Pairs paid twice | 26 |
| Excess paid | EUR 197,100.90 |
| Active vendor records without REPRF | 38.1% |
| Paid pairs involving such a vendor | 20 |

If you get more than 100 pairs, the script skipped rule 6 and counts every monthly rent payment as a duplicate. If you get fewer than 26 paid pairs, look at rule 5 first. If the count is right but the amount is too high, the script added up pairs instead of invoices (rule 8). When the numbers match, save the script: that is your reusable test.
