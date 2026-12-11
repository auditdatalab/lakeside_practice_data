# Answer key: what is hidden in the practice dataset

Try the tests first. The full list of planted cases, by document number, is in answer_key.csv in this folder. Each row has TEST, CASE, VERDICT (REAL for a true finding, NOISE for a legitimate look alike), ROLE, BUKRS, BELNR, LIFNR, PERNR, XBLNR, AMOUNT and a plain English DETAIL.

The dataset is rebuilt from a fixed random seed, so these numbers are the same on every machine. The script generator/check_all.py reproduces every count below.

## Expected results per test

| Test | What is planted (REAL) | Look alikes (NOISE) | A simple test returns |
|---|---|---|---|
| A01 Duplicate vendor invoices | 34 duplicate pairs, of which 26 paid twice (EUR 197,100.90 paid more than once); 3 of the 34 are a recurring charge posted twice in one month | 20 reversals, 9 recurring charges at a fixed amount (5 quote the same contract number every month, 4 a generic word or nothing), 15 down payments, 80 full credit memos quoting the invoice reference (40 of them MIRO credit memos, which enter the naive test) | 440 pairs on an exact match; 115 pairs, 102 of them paid twice, if recurring charges are not recognised |
| A02 Journals entered after period close | 60 manual journals (SA) entered after the close date of their period | 40 year end adjustments in period 13, entered before its close | 60 when the close date is looked up by period (MONAT); 79 when it is looked up by the month of the posting date, because 19 period 13 adjustments then look late |
| A03 Invoices just under the approval limit | 46 invoices without PO from one consulting vendor between EUR 4,800 and 4,999.99 | 44 other invoices in that range, spread over many vendors | 90 lines; the cluster appears when you group by vendor |
| A04 Invoice paid, goods not received | 25 paid MIRO invoices: 15 with no goods receipt at all, 10 where part of the quantity never arrived | Service items without goods receipt by design (EKPO WEPOS empty); 325 invoices whose goods receipt was posted a few days after the invoice but before payment | 950 invoices if service items are not excluded, 25 when only goods items (WEPOS X) are compared |
| A05 Vendor bank account equals employee bank account | 4 vendors | 6 employee vendors (account group ZEMP) | 10 matches |
| A06 Bank account switched around a payment run | 3 payments: the vendor's account was replaced the evening before a payment run and restored the next morning | 25 permanent bank changes | 382 payments from 27 vendors went to an account that is not in LFBK today; 3 when you look for an account used only once between payments to the usual account (REGUH alone), or for an account inserted and deleted within 14 days (CDPOS) |
| A07 Invoice dated before the purchase order | 35 invoices | none | 35 |
| A08 Dormant vendor reactivated with a bank change | 3 vendors: no postings until autumn 2025, bank change, then a large invoice paid within days by manual payment | 3 seasonal vendors without a bank change; 25 bank changes on active vendors | 3 vendors with a first posting from September and a bank change |
| A09 Vendor created and invoiced by the same user | 20 invoices, 3 vendors created in 2025 by AP clerk TNOWAK | none | 20 |

## Lab 1 in detail: Duplicate vendor invoices SAP did not catch

Results of the Lab 1 prompt (reference solution: labs/01_duplicate_invoices/solution.py):

| Step | Result |
|---|---|
| Vendor invoice lines (document types KR and RE) | 25,104 |
| Naive test: exact match on company code, vendor, amount and reference | **440 pairs** |
| After removing reversals (STBLG filled) | 25,064 lines |
| After removing credit notes (SHKZG S) | 25,024 lines |
| References without any digit after cleaning (counted as empty) | 284 lines |
| Recurring charges (same supplier, amount and reference in 3 or more months) | **9 charges with 71 invoices**: 6 cleared with one invoice per month, 3 with a month posted twice (3 pairs) |
| Other lines: after cleaning references, grouping vendors by tax number or bank account, 90 day window | 31 pairs |
| Duplicate pairs reported (31 plus 3 recurring exceptions) | **34 pairs in 32 cases** |
| Both invoices cleared by a payment (ZP or KZ) | **26 pairs** |
| Money paid more than once | **EUR 197,100.90** in 24 duplicate groups |
| Paid pairs that the naive test missed completely | **9** |
| Pairs cleared on both sides but not paid twice (the "cleared is not paid" trap) | 3 |
| Active vendor records without the duplicate check flag (LFB1 REPRF empty) | **268 of 704 = 38.1%** |
| Paid pairs involving a vendor without the flag | **20 of 26** |
| Cases paid more than once involving a vendor without the flag (the Lab 1 check) | **18 of 24** |

Reconciliation of the 440 naive pairs, so that every pair has a reason:

| Reason | Pairs |
|---|---|
| Reversed or reversal document | 60 |
| Credit note | 40 |
| Recurring charge, one invoice per month (cleared) | 319 |
| Recurring charge posted twice in one month (exception) | 3 |
| Invoice dates more than 90 days apart | 0 |
| Duplicate invoice | 18 |
| **Naive total** | **440** |
| Plus duplicate pairs the naive test missed (reference typed differently, or a second vendor account) | 13 |
| **Duplicate pairs reported (3 plus 18 plus 13)** | **34** |

How the 26 paid pairs break down:

* **15 pairs with the identical reference on the same vendor account** (the naive test finds them): 4 posted once against the purchase order (MIRO) and once as a direct invoice (FB60), 6 entered twice with identical data, 2 supplier reminders posted as new invoices with a new invoice date, and one invoice posted three times (3 pairs).
* **5 pairs with the reference typed differently**: a space, leading zeros, the letter O for a zero, slash versus dash, lower case.
* **4 pairs with the same supplier under two vendor accounts**: 2 linked by tax number, 2 by the same bank account.
* **2 recurring charges posted twice in one month**: a leasing instalment (reference LV 2023 0817, EUR 6,500.00, October) and a quarterly service fee (reference SV 88231, EUR 4,200.90, July). Each instalment was entered once from the emailed PDF and once from the paper copy, dated the day it arrived. The leasing vendor has no duplicate check flag; the service fee vendor has one, but SAP's check compares the invoice date, which differed. Both postings were paid in the same payment run.
* In **3 of the 24 paid cases** the supplier later sent a credit note refunding the duplicate (EUR 29,111.57 in total); in the other 21 nobody noticed.

The 8 duplicate pairs that were not paid twice: 3 were cleared against a supplier credit note (clearing document type AB, so "cleared" but not paid), 3 carry payment block A (one of them the August rent under contract 77120, posted twice), and 2 were still open and not yet due on the extraction date.

**Reader challenge (one invoice paid three times):** case A01_01, vendor 0000100523, reference INV99355, EUR 7,323.79, documents 1900001338, 1900001984 and 1900002185 in company code 1000. It counts as 3 pairs and EUR 14,647.58 of the money paid more than once.

## Typical mistakes to look for when an AI writes the duplicate test

* Treats LIFNR or BELNR as numbers and loses the leading zeros, so joins fail.
* Skips the recurring charge rule: every monthly instalment under the same contract number then pairs with the next one, and the script reports 115 pairs, 102 of them "paid twice".
* Links vendors by tax number but forgets the shared bank account, and finds only 24 of the 26 paid pairs.
* Looks for an IBAN in LFBK. LFBK has no IBAN; compare BANKS, BANKL and BANKN, or join TIBAN.
* Counts "cleared" as "paid" and reports 29 paid pairs instead of 26.
* Forgets to restrict the test to invoice document types and pairs a down payment (KZ) with its final invoice.
* Compares posting dates instead of invoice dates (BLDAT), which changes the 90 day window.
