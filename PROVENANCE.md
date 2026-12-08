# Provenance log

**Dataset:** Lakeside practice data by Audit Data Lab, version 1.1
**Built:** 8 December 2026

## Sources used

* SAP's publicly documented table and field names (T001, LFA1, LFB1, LFBK, TIBAN, EKKO, EKPO, EKBE, BKPF, BSEG, BSIK, BSAK, REGUH, REGUP, PA0001, PA0002, PA0009, ANLA, CDHDR, CDPOS, SKA1, SKAT) and standard behaviour described in public documentation (document types, posting keys, clearing, reversal link, duplicate invoice check flag).
* General, textbook audit analytics test ideas (duplicate payments, period cut off, threshold clustering, three way match, segregation of duties, vendor and employee bank match, vendor bank changes), which are widely published.

## Sources NOT used

* No data, file, script, template, configuration or document from any employer, client or real SAP system.
* No real company, supplier, employee or bank account. Names are built at random from invented word lists; IBANs are random numbers with a valid check digit; tax numbers are random.

## How it was made

* Written from scratch in Python (generator/generate.py, generator/make_raw.py), using only the standard library.
* All values come from a pseudo random generator with the fixed seed 20250101, so anyone can rebuild an identical copy.
* The planted findings and their target counts were designed first (see ANSWER_KEY), then the generator was tuned until the reference tests returned exactly those counts.

## Change log

* v1, 7 December 2026: first release. Nine planted findings with look alikes, issue 1 figures reproduced exactly.
* v1.1, 8 December 2026, after practitioner review: replaced "round amount invoices without PO" (a normal business case) with "invoice paid, goods not received", and "night and weekend journals" (normal in round the clock businesses) with "bank account switched around a payment run". Added goods receipts (WE documents) and purchase order history (EKBE); invoices against purchase orders now post item by item to GR/IR. Bank changes now appear as deleted and inserted LFBK records, with IBANs in TIBAN. Payments now come from payment runs with run data (REGUH, REGUP), payment methods, house banks and cash discount. Added the Start here notebook for Google Colab. Issue 1 figures unchanged.
