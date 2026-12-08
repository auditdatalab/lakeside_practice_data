# Answer key: what is hidden in the practice dataset

Try the tests first. The full list of planted cases, by document number, is in answer_key.csv in this folder. Each row has TEST, CASE, VERDICT (REAL for a true finding, NOISE for a legitimate look alike), ROLE, BUKRS, BELNR, LIFNR, PERNR, XBLNR, AMOUNT and a plain English DETAIL.

The dataset is rebuilt from a fixed random seed, so these numbers are the same on every machine. The script reference_tests/check_all.py reproduces every count below.

## Expected results per test

| Test | What is planted (REAL) | Look alikes (NOISE) | A simple test returns |
|---|---|---|---|
| A01 Duplicate vendor invoices | 31 duplicate pairs, of which 24 paid twice (EUR 186,400.00 paid more than once) | 20 reversals, 9 rent and leasing vendors with generic or blank references, 15 down payments, 80 full credit memos quoting the invoice reference (40 of them MIRO credit memos, which enter the naive test) | 412 pairs on an exact match |
| A02 Journals entered after period close | 60 manual journals (SA) entered after the close date of their period | 40 year end adjustments in period 13, entered before its close | 60 when the close date is looked up by period (MONAT); 79 when it is looked up by the month of the posting date, because 19 period 13 adjustments then look late |
| A03 Invoices just under the approval limit | 46 invoices without PO from one consulting vendor between EUR 4,800 and 4,999.99 | 44 other invoices in that range, spread over many vendors | 90 lines; the cluster appears when you group by vendor |
| A04 Invoice paid, goods not received | 25 paid MIRO invoices: 15 with no goods receipt at all, 10 where part of the quantity never arrived | Service items without goods receipt by design (EKPO WEPOS empty); 325 invoices whose goods receipt was posted a few days after the invoice but before payment | 950 invoices if service items are not excluded, 25 when only goods items (WEPOS X) are compared |
| A05 Vendor bank account equals employee bank account | 4 vendors | 6 employee vendors (account group ZEMP) | 10 matches |
| A06 Bank account switched around a payment run | 3 payments: the vendor's account was replaced the evening before a payment run and restored the next morning | 25 permanent bank changes | 382 payments from 27 vendors went to an account that is not in LFBK today; 3 when you look for an account used only once between payments to the usual account (REGUH alone), or for an account inserted and deleted within 14 days (CDPOS) |
| A07 Invoice dated before the purchase order | 35 invoices | none | 35 |
| A08 Dormant vendor reactivated with a bank change | 3 vendors: no postings until autumn 2025, bank change, then a large invoice paid within days by manual payment | 3 seasonal vendors without a bank change; 25 bank changes on active vendors | 3 vendors with a first posting from September and a bank change |
| A09 Vendor created and invoiced by the same user | 20 invoices, 3 vendors created in 2025 by AP clerk TNOWAK | none | 20 |

## Issue 1 in detail: duplicate vendor invoices

Results of the issue 1 prompt (reference script: reference_tests/duplicate_invoices.py, or duplicate_invoices.sql for DuckDB):

| Step | Result |
|---|---|
| Vendor invoice lines (document types KR and RE) | 25,101 |
| Naive test: exact match on company code, vendor, amount and reference | **412 pairs** |
| After removing reversals (STBLG filled) | 25,061 lines |
| After removing credit notes (SHKZG S) | 25,021 lines |
| Set aside: blank or generic references without digits | 328 lines |
| After cleaning references, grouping vendors by tax number or bank account, 90 day window | **31 pairs** |
| Both invoices cleared by a payment (ZP or KZ) | **24 pairs** |
| Money paid more than once | **EUR 186,400.00** in 22 duplicate groups |
| Paid pairs that the naive test missed completely | **9** |
| Pairs cleared on both sides but not paid twice (the "cleared is not paid" trap) | 3 |
| Active vendor records without the duplicate check flag (LFB1 REPRF empty) | **268 of 704 = 38.1%** |
| Paid pairs involving a vendor without the flag | **19 of 24** |

How the 24 paid pairs break down:

* **15 pairs with the identical reference on the same vendor account** (the naive test finds them): 4 posted once against the purchase order (MIRO) and once as a direct invoice (FB60), 6 entered twice with identical data, 2 supplier reminders posted as new invoices with a new invoice date, and one invoice posted three times (3 pairs).
* **5 pairs with the reference typed differently**: a space, leading zeros, the letter O for a zero, slash versus dash, lower case.
* **4 pairs with the same supplier under two vendor accounts**: 2 linked by tax number, 2 by the same bank account.
* In **3 of the 22 cases** the supplier later sent a credit note refunding the duplicate (EUR 29,111.57 in total); in the other 19 nobody noticed.

The 7 duplicate pairs that were not paid twice: 3 were cleared against a supplier credit note (clearing document type AB, so "cleared" but not paid), 2 carry payment block A, and 2 were still open and not yet due on the extraction date.

**Reader challenge (one invoice paid three times):** case A01_01, vendor 0000100523, reference INV99355, EUR 7,323.79, documents 1900001338, 1900001984 and 1900002185 in company code 1000. It counts as 3 pairs and EUR 14,647.58 of the money paid more than once.

## Typical mistakes to look for when an AI writes the duplicate test

* Treats LIFNR or BELNR as numbers and loses the leading zeros, so joins fail.
* Links vendors by tax number but forgets the shared bank account, and finds only 22 of the 24 paid pairs.
* Looks for an IBAN in LFBK. LFBK has no IBAN; compare BANKS, BANKL and BANKN, or join TIBAN.
* Counts "cleared" as "paid" and reports 27 paid pairs instead of 24.
* Forgets to restrict the test to invoice document types and pairs a down payment (KZ) with its final invoice.
* Compares posting dates instead of invoice dates (BLDAT), which changes the 90 day window.
