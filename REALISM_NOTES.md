# Simplifications and assumptions

The aim is "realistic enough that an auditor recognises it", not a perfect copy of an SAP system. These are the conscious simplifications. Version 1.1 removed several of them after review by an SAP audit practitioner (see the change log in PROVENANCE.md).

1. **BSEG has 25 fields** instead of several hundred. BSIK and BSAK are derived from it.
2. **One currency per company code.** Every document is in the company code currency, so WRBTR equals DMBTR.
3. **Goods receipts are included as accounting documents (WE) and in EKBE,** but there are no MKPF/MSEG material document tables and no stock balances. Receipts from December 2024 appear in EKBE only.
4. **MIRO invoices** use the same number for the invoice document and the accounting document. In a real system the RBKP invoice number and the FI document number usually differ and are linked through AWKEY.
5. **Down payment clearing is simplified:** one clearing document (type AB) clears the down payment and the final invoice, instead of the full transfer posting.
6. **Bank changes** are logged as one deleted and one inserted LFBK record, as XK02 does; TIBAN keeps the IBANs of old accounts. Real systems can also hold several accounts per vendor (partner bank types) and IBAN changes logged under their own change object; here every vendor has one account at a time.
7. **Payment runs** have one run per company code and run date, no proposal records, and no payment medium or bank statement. The outgoing payments clearing account 113109 is therefore never cleared by a bank statement posting.
8. **Cash discount** is posted to one account without the tax correction a real system makes.
9. **Number ranges** follow common defaults (SA 01, AB 015, AF 02, WE 49, KZ 15, KG 17, KR 19, ZP 20, RE 51). Numbers are assigned in entry order per company code and document type.
10. **No public holidays.** Working days are Monday to Friday. Times are server time, one time zone for all three company codes.
11. **Payments made in January 2026** are not in the extract. Their numbers still appear in AUGBL of the December invoices they cleared.
12. **Dormant vendors** are defined within 2025 (no postings until autumn), because the extract covers one year only.
