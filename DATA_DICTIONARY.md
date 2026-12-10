# Audit Data Lab practice dataset: data dictionary

Paste this whole file into your AI assistant before you ask it to write a test. It tells the AI what each table and field means, how the tables join, and which traps to expect. Everything below describes invented data.

## The company

**Lakeside Components Group** is a fictional industrial manufacturer with three company codes:

| BUKRS | Company | Country | Currency |
|---|---|---|---|
| 1000 | Lakeside Components GmbH | Germany | EUR |
| 2000 | Lakeside Components Polska Sp. z o.o. | Poland | PLN |
| 3000 | Lakeside Components UK Ltd | United Kingdom | GBP |

Fiscal year 2025 equals the calendar year, with periods 1 to 12 and special period 13 for year end adjustments. The data was extracted on 31 January 2026.

Business rules that the tests rely on:

* **Approval limit:** in company code 1000, a vendor invoice without a purchase order above EUR 5,000 (gross) needs a second approval.
* **Period close:** each month is closed on the 5th working day of the following month. December closes on 21 January 2026, period 13 on 6 February 2026. The exact dates are in CLOSE_CALENDAR.csv.
* **Payment runs:** the automatic payment program (F110, document type ZP) runs on Tuesdays and Thursdays and pays all due items per vendor in one payment. Vendors with payment terms Z214 are paid within 14 days with 2% cash discount. Urgent manual payments use document type KZ and do not appear in the payment run tables REGUH and REGUP.
* **Three way match:** goods items on a purchase order (EKPO WEPOS = X) need a goods receipt before the invoice is paid. Service items (WEPOS empty) have no goods receipt.
* **Roles:** master data staff create vendors; accounts payable clerks post invoices; GL accountants post manual journals; treasury runs payments.

| User | Company code | Role |
|---|---|---|
| SBERGER, AKLEIN | 1000 | Master data |
| MWOJCIK | 2000 | Master data |
| JHARRIS | 3000 | Master data |
| HBRAUN, UVOGEL, GKRAWCZYK, LMORGAN | all | Former master data staff (created older vendors) |
| LSCHMIDT, PHOFMANN, KWAGNER | 1000 | Accounts payable |
| TNOWAK, AKOWALSKA | 2000 | Accounts payable |
| RPATEL, EJONES | 3000 | Accounts payable |
| FMUELLER, CSCHULZ | 1000 | General ledger |
| KZIELINSKI | 2000 | General ledger |
| DTAYLOR | 3000 | General ledger |
| BFISCHER, JWEBER, MKOCH, PLEWANDOWSKI, EDUDEK, SCLARKE | per country | Purchasing |
| NBECKER, MSZYMANSKA, OWRIGHT | 1000, 2000, 3000 | Treasury (payments) |
| WLANGE, RSTEIN, GMAJEWSKI, TBROOKS | 1000, 1000, 2000, 3000 | Warehouse (goods receipts) |
| BATCH_FI | all | System user: recurring entries, depreciation run |
| IF_TRAVEL | 1000 | System user: nightly travel expense interface |

## File format

* Folder INPUTS: one CSV file per table, UTF 8, comma separated, header row, dot as decimal separator, dates as YYYY MM DD with dashes (ISO format), times as HH:MM:SS.
* **Read every column as text first.** Key fields keep their SAP leading zeros (LIFNR 0000100622, BELNR 1900003663). If a tool converts them to numbers, joins break.
* Amounts (WRBTR, DMBTR) are always positive. The sign is in SHKZG: S means debit, H means credit.
* Empty means blank in SAP (for example STBLG empty means the document was not reversed).
* The script generator/make_raw.py creates a folder RAW_SE16N with the same data as an SE16N style text download: pipes, title lines, dates as DD.MM.YYYY, amounts as 1.234,56, leading zeros removed. Run it in the dataset folder with python generator/make_raw.py . and use the result to practise cleaning; use INPUTS for tests.

## How the tables join

* A document is identified by **BUKRS + BELNR + GJAHR**. BKPF has one row per document, BSEG one row per line.
* BSEG.LIFNR joins to LFA1.LIFNR (vendor), and BSEG.LIFNR + BSEG.BUKRS to LFB1 (vendor settings per company code).
* LFBK.LIFNR joins to LFA1.LIFNR (vendor bank account). LFBK has no IBAN: join LFBK to TIBAN on BANKS + BANKL + BANKN to get it. PA0009 (employee bank) has its own IBAN field.
* BSEG.EBELN + EBELP join to EKKO (purchase order header) and EKPO (items). EKBE holds the purchase order history: every goods receipt (VGABE 1) and invoice (VGABE 2) per item, with quantities.
* EKBE.BELNR with VGABE 2 is the invoice document number in BKPF. EKBE.BELNR with VGABE 1 is the material document number; the related accounting document (type WE) carries it in BKPF.AWKEY (material document number followed by the year).
* REGUH.VBLNR is the payment document number in BKPF (automatic payment runs only). REGUH shows the bank account the money was actually sent to. REGUP lists the invoices paid by each payment.
* BSEG.AUGBL is the clearing document number. Join BSEG.BUKRS + BSEG.AUGBL to BKPF.BUKRS + BKPF.BELNR to see what kind of document cleared the line (payment ZP or KZ, clearing AB, or a reversal).
* BKPF.STBLG is the reversal link: filled on both the reversed document and its reversal document.
* CDHDR + CDPOS (OBJECTCLAS KRED, OBJECTID = LIFNR) record vendor master changes. A bank change appears as one LFBK record deleted (CHNGIND D) and one inserted (CHNGIND I); the bank account is inside TABKEY.
* BKPF.MONAT + CLOSE_CALENDAR.MONAT give the close date of the posting period.

## Tables and fields

### T001: company codes
BUKRS company code; BUTXT name; ORT01 city; LAND1 country; WAERS local currency; KTOPL chart of accounts (LCCA for all).

### SKA1 and SKAT: GL accounts
SAKNR account number; XBILK X for balance sheet accounts, empty for profit and loss; TXT50 account name (in SKAT). Key accounts: 160000 trade payables (vendor reconciliation account), 191100 GR/IR clearing (goods received, invoice received), 300000 raw materials inventory, 154000 input VAT, 159000 down payments made, 113109 bank outgoing payments clearing, 276000 cash discount received, 196000 accrued expenses.

### LFA1: vendor master (general data)
* LIFNR vendor number (10 characters, leading zeros).
* NAME1 name; STRAS street; PSTLZ postal code; ORT01 city; LAND1 country.
* STCD1 tax number. Two vendor accounts with the same STCD1 are the same supplier. Empty for employee vendors.
* KTOKK account group: ZDOM normal vendor, ZEMP employee paid as a vendor (travel expense refunds).
* ERDAT creation date; ERNAM user who created the vendor.
* SPERR X if posting is blocked; LOEVM X if marked for deletion.

### LFB1: vendor per company code
LIFNR; BUKRS; AKONT reconciliation account; ZTERM payment terms; ZWELS payment method (T domestic transfer, U foreign transfer); **REPRF duplicate invoice check flag** (X means SAP's duplicate invoice check runs for this vendor in this company code, empty means it never runs); ERDAT; ERNAM; SPERR X if blocked for this company code.

### LFBK: vendor bank accounts
LIFNR; BANKS bank country; BANKL bank key (sort code); BANKN account number; BKONT control key; BVTYP partner bank type; KOINH account holder. The key is LIFNR + BANKS + BANKL + BANKN. This file shows the bank details as they were on the extraction date: an account that was replaced during 2025 is no longer here.

### TIBAN: IBANs of bank accounts
BANKS, BANKL, BANKN, BKONT: the bank account; IBAN; VALID_FROM. One row per bank account that was ever used in vendor master data, including accounts that were later removed from LFBK.

### EKKO and EKPO: purchase orders
EKKO: EBELN purchase order number; BUKRS; BSART order type (NB standard); LIFNR vendor; BEDAT purchase order date; ERNAM creator; WAERS currency.
EKPO: EBELN; EBELP item; MATNR material (empty for services); TXZ01 short text; MENGE ordered quantity; MEINS unit (ST pieces, AU activity units); NETPR net price; NETWR net value; KNTTP account assignment (K cost center for services); WEPOS X if a goods receipt is expected; WEBRE X if the invoice is verified against goods receipts.

### EKBE: purchase order history
EBELN, EBELP: purchase order item. VGABE 1 goods receipt, 2 invoice. GJAHR and BELNR: material document (goods receipts) or invoice document (invoices). BUZEI line. BEWTP E goods receipt, Q invoice. BWART movement type (101 goods receipt, 122 return to vendor). BUDAT posting date. MENGE quantity. DMBTR net value. WAERS. SHKZG S adds, H reverses (returns and credit memos). Receipts from December 2024 for orders invoiced in 2025 are included with GJAHR 2024; they have no accounting document in this extract.

### BKPF: accounting document header
* BUKRS, BELNR, GJAHR: document key.
* BLART document type: KR vendor invoice without PO (FB60), RE invoice against a PO (MIRO, also used for MIRO credit memos), KG vendor credit note, WE goods receipt (MIGO), ZP automatic payment, KZ manual payment or down payment, AB clearing document, SA manual GL journal, AF depreciation run.
* BLDAT invoice or document date (the date printed on the supplier's invoice).
* BUDAT posting date (decides the period). MONAT posting period, 13 for year end adjustments.
* CPUDT entry date and CPUTM entry time: when the user actually saved the document. Comparing CPUDT with BUDAT shows late entries.
* USNAM user who posted. TCODE transaction used (FB60, MIRO, FB65, FB50, FB08 reversal, F110 payment run, FBD5 recurring entries, PRRW travel interface, AFAB depreciation, plus manual payment and clearing transactions).
* XBLNR reference: the supplier's invoice number as typed by the clerk. It is free text, so spaces, leading zeros, dashes, slashes and lower case vary.
* BKTXT header text. WAERS document currency (always the company code currency in this dataset).
* STBLG reversal document number; STJAH its fiscal year.
* AWKEY reference key: for goods receipts the material document number and year, for MIRO invoices the invoice document number and year.

### BSEG: accounting document lines (simplified, 25 of several hundred fields)
* BUKRS, BELNR, GJAHR, BUZEI (line number).
* BSCHL posting key: 31 vendor invoice (credit), 21 vendor credit note (debit), 25 vendor payment (debit), 29 down payment (debit), 40 GL debit, 50 GL credit, 86 GR/IR debit and 87 GR/IR credit (in invoices), 89 inventory debit, 81 consumption debit, 96 GR/IR credit, 99 and 91 their reversal in returns.
* KOART account type: K vendor line, S GL line.
* SHKZG S debit, H credit. WRBTR amount in document currency; DMBTR amount in local currency (equal here).
* MWSKZ tax code (V1 19% Germany, V3 23% Poland, V5 20% UK, V0 no tax).
* HKONT GL account (160000 on vendor lines). LIFNR vendor (vendor lines only).
* UMSKZ special GL indicator: A means down payment. Empty for normal items.
* ZFBDT baseline date for payment; ZTERM payment terms (Z014, Z030, Z045, Z060 days net, Z214 2% discount within 14 days or net 30, 0001 immediately); ZLSPR payment block (A blocked for payment, R invoice in dispute); ZLSCH payment method; HBKID house bank (on bank lines).
* AUGDT clearing date and AUGBL clearing document. Filled on vendor lines once the item is cleared. **Cleared is not the same as paid**: check the clearing document type in BKPF. Some invoices from December 2025 were paid in January 2026: their AUGBL points to a 2026 payment that is not part of this extract.
* EBELN, EBELP purchase order and item, MENGE quantity (on GR/IR, inventory and expense lines of goods receipts and MIRO invoices; not on the vendor line). KOSTL cost center. SGTXT line text.
* A payment document has a vendor line (25) for the gross amount of the items it clears, a bank line (50, account 113109) for the amount sent, and a cash discount line (50, account 276000) when discount was taken.

### BSIK and BSAK: vendor open and cleared items
The same vendor lines as BSEG (KOART K) with key header fields copied in (BUDAT, BLDAT, CPUDT, XBLNR, BLART, MONAT, WAERS). BSIK holds items still open on 31 January 2026, BSAK the cleared ones. Many auditors extract these two instead of BSEG. BSIK + BSAK together equal the vendor lines of BSEG.

### PA0001, PA0002, PA0009: employees (HR)
PA0001 organisational assignment: PERNR personnel number, BUKRS, KOSTL, ENAME full name. PA0002 personal data: NACHN last name, VORNA first name. PA0009 bank details: BANKS, BANKL, BANKN, IBAN, EMFTX payee. BEGDA and ENDDA are validity dates (9999 12 31 means open ended).

### ANLA: fixed assets
BUKRS; ANLN1 asset number; ANLN2 sub number; ANLKL asset class (1000 buildings, 2000 machinery, 3100 vehicles, 3200 IT hardware); TXT50 description; AKTIV capitalisation date; KOSTL cost center.

### REGUH and REGUP: payment run data
REGUH, one row per payment made by the automatic payment program: LAUFD run date and LAUFI run identifier; XVORL empty for real runs (X would be a proposal); ZBUKR paying company code; LIFNR; VBLNR payment document number; ZALDT posting date; RZAWE payment method; HBKID house bank; ZNME1 payee name; **ZBNKS, ZBNKL, ZBNKN, ZIBAN: the bank account the money was sent to**; RBETR amount paid; RSKON cash discount; WAERS.
REGUP, one row per item paid: LAUFD, LAUFI, ZBUKR, LIFNR, VBLNR, then BUKRS, BELNR, GJAHR, BUZEI of the invoice or credit note, BLART, XBLNR, WRBTR, SHKZG, SKNTO cash discount.
REGUH is the best evidence of where money went: it keeps the bank details used at the time of payment, even if the vendor master was changed back later or the change was not logged.

### CDHDR and CDPOS: change documents for vendor bank details
CDHDR: OBJECTCLAS (KRED = vendor), OBJECTID (vendor number), CHANGENR, USERNAME, UDATE change date, UTIME change time, TCODE (XK02). CDPOS: CHANGENR, TABNAME (LFBK), TABKEY (client 100, vendor number, bank country, bank key and account number, padded with spaces), FNAME (KEY), CHNGIND (I = record inserted, D = record deleted), VALUE_OLD, VALUE_NEW (empty for inserted and deleted records). A replaced bank account shows up as one D and one I under the same change number.

### CLOSE_CALENDAR (not an SAP table)
GJAHR, MONAT, CLOSE_DATE: the date finance closed each period, as you would get it from the finance team.

## Traps the AI should know about

1. Read keys as text; never drop leading zeros.
2. Amounts are positive; use SHKZG for the sign.
3. A reversed invoice, its reversal and the corrected posting share reference and amount. Exclude documents with STBLG filled.
4. Credit notes can be KG documents or RE documents with SHKZG S on the vendor line.
5. Rent, leasing and service contract invoices arrive at the same amount every month or quarter. Most quote the same contract number every time; some carry a generic reference (RENT, LEASE, SERVICE FEE) or none at all.
6. Down payments (UMSKZ A, document type KZ) are cleared against the final invoice with a clearing document (AB), not paid twice.
7. "Cleared" can mean paid, offset by a credit note, or reversed. Look up the clearing document type.
8. Year end adjustments in period 13 are entered in January and February 2026. That is allowed until the period 13 close.
9. Employee vendors (account group ZEMP) share the employee's bank account on purpose.
10. Service items (EKPO WEPOS empty) never get a goods receipt. Compare goods receipts and invoices only for items with WEPOS = X, and use quantities from EKBE, signed with SHKZG.
11. LFBK shows today's bank account only. To see where a payment really went, use REGUH; to see when an account was changed, use CDHDR and CDPOS. Payments before a permanent bank change went to the old account, which is normal.
