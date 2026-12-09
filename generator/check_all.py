"""Checks every planted finding against the answer key. Run from the dataset folder: python generator/check_all.py ."""
import sys, os
import pandas as pd
B = sys.argv[1]
rd = lambda n: pd.read_csv(os.path.join(B, "INPUTS", n + ".csv"), dtype=str, keep_default_na=False)
bkpf, bseg, lfa1, lfbk, ekko, ekpo, ekbe = rd("BKPF"), rd("BSEG"), rd("LFA1"), rd("LFBK"), rd("EKKO"), rd("EKPO"), rd("EKBE")
pa9, cdhdr, cdpos, cal, tiban, reguh = rd("PA0009"), rd("CDHDR"), rd("CDPOS"), rd("CLOSE_CALENDAR"), rd("TIBAN"), rd("REGUH")
key = pd.read_csv(os.path.join(B, "ANSWER_KEY", "answer_key.csv"), dtype=str, keep_default_na=False)
K = ["BUKRS", "BELNR", "GJAHR"]
bseg["AMT"] = bseg.WRBTR.astype(float) * bseg.SHKZG.map({"S": 1, "H": -1})
bal = bseg.groupby(K).AMT.sum().round(2)
print("unbalanced documents:", int((bal != 0).sum()))
def real(t):
    k = key[(key.TEST == t) & (key.VERDICT == "REAL")]
    return set(zip(k.BUKRS, k.BELNR))
def cmp(name, found, t):
    exp = real(t)
    print(f"{name}: found {len(found)}, key {len(exp)}, missing {len(exp - found)}, extra {len(found - exp)}")
pairs = lambda df: set(zip(df.BUKRS, df.BELNR))

# A02 journals entered after the close of their period
sa = bkpf[bkpf.BLART == "SA"].merge(cal[["MONAT", "CLOSE_DATE"]], on="MONAT")
cmp("A02 post close", pairs(sa[sa.CPUDT > sa.CLOSE_DATE]), "A02_POST_CLOSE_JOURNALS")

v = bseg[bseg.KOART == "K"].merge(bkpf, on=K)
inv = v[v.BLART.isin(["KR", "RE"]) & (v.SHKZG == "H")]
payset = pairs(bkpf[bkpf.BLART.isin(["ZP", "KZ"])])

# A03 just under the approval limit
w = inv.WRBTR.astype(float)
cmp("A03 4800 to 4999.99 EUR, no PO", pairs(inv[(w >= 4800) & (w < 5000) & (inv.BUKRS == "1000") & (inv.BLART == "KR")]), "A03_APPROVAL_LIMIT")

# A04 invoiced quantity above received quantity (goods items only), invoice paid
e = ekbe.copy(); e["Q"] = e.MENGE.astype(float) * e.SHKZG.map({"S": 1, "H": -1})
gr = e[e.VGABE == "1"].groupby(["EBELN", "EBELP"]).Q.sum()
ir = e[e.VGABE == "2"].groupby(["EBELN", "EBELP"]).Q.sum()
cmpq = pd.concat([gr.rename("GR"), ir.rename("IR")], axis=1).fillna(0).reset_index()
cmpq = cmpq.merge(ekpo[["EBELN", "EBELP", "WEPOS"]], on=["EBELN", "EBELP"])
allitems = cmpq[cmpq.IR > cmpq.GR]
print("A04 naive (all items, incl. services):", len(allitems.merge(e[e.VGABE == "2"], on=["EBELN", "EBELP"]).BELNR.unique()), "invoices")
over = allitems[allitems.WEPOS == "X"]
irdocs = e[e.VGABE == "2"].merge(over[["EBELN", "EBELP"]], on=["EBELN", "EBELP"])
irdocs = irdocs.merge(ekko[["EBELN", "BUKRS"]], on="EBELN")
paid = inv[[ (b, a) in payset for b, a in zip(inv.BUKRS, inv.AUGBL)]]
cmp("A04 goods not received, paid", pairs(irdocs) & pairs(paid), "A04_GOODS_NOT_RECEIVED")

# A05 vendor bank account equals employee bank account
vb = lfbk.merge(tiban, on=["BANKS", "BANKL", "BANKN"])
print("A05 vendor IBAN = employee IBAN:", len(vb.merge(pa9[["PERNR", "IBAN"]], on="IBAN")), "(key: 4 real + 6 employee vendors)")

# A06 payment to a bank account that is not the vendor's current account
r = reguh.merge(lfbk, left_on=["LIFNR", "ZBNKS", "ZBNKL", "ZBNKN"], right_on=["LIFNR", "BANKS", "BANKL", "BANKN"], how="left", indicator=True)
notcur = r[r._merge == "left_only"]
print("A06 naive: payments to an account that is not in LFBK today:", len(notcur), "from", notcur.LIFNR.nunique(), "vendors")
# refined: the account was used for that vendor only between two other accounts (sandwich), checked with REGUH only
rr = reguh.sort_values(["LIFNR", "LAUFD", "VBLNR"]).copy(); rr["ACC"] = rr.ZBNKS + rr.ZBNKL + rr.ZBNKN
found = []
for l, g in rr.groupby("LIFNR"):
    accs = list(g.ACC)
    for i in range(1, len(accs) - 1):
        if accs[i] != accs[i - 1] and accs[i] != accs[i + 1] and accs[i - 1] == accs[i + 1]:
            found.append((g.iloc[i].ZBUKR, g.iloc[i].VBLNR))
cmp("A06 account used once between two payments to the usual account", set(found), "A06_TEMPORARY_BANK_CHANGE")
ins = cdpos[cdpos.CHNGIND == "I"].merge(cdhdr[["CHANGENR", "UDATE"]], on="CHANGENR")
dele = cdpos[cdpos.CHNGIND == "D"].merge(cdhdr[["CHANGENR", "UDATE"]], on="CHANGENR")
x = ins.merge(dele, on=["OBJECTID", "TABKEY"], suffixes=("_I", "_D"))
x = x[(pd.to_datetime(x.UDATE_D) - pd.to_datetime(x.UDATE_I)).dt.days.between(0, 14)]
print("A06 via change documents: accounts inserted and deleted within 14 days:", len(x), "vendors", sorted(x.OBJECTID))

# A07 invoice dated before the purchase order
re_ = inv[inv.BLART == "RE"].merge(bseg[(bseg.EBELN != "")][K + ["EBELN"]].drop_duplicates(K), on=K, suffixes=("", "_I"))
re_ = re_.merge(ekko[["EBELN", "BEDAT"]], left_on="EBELN_I", right_on="EBELN")
cmp("A07 invoice before PO", pairs(re_[re_.BLDAT < re_.BEDAT]), "A07_INVOICE_BEFORE_PO")

# A08 dormant vendors with a bank change
first = inv.groupby("LIFNR").BUDAT.min()
late = first[first >= "2025-09-01"].index
cand = sorted(l for l in late if l in set(cdhdr.OBJECTID))
print("A08 first posting from September with a bank change:", cand, "| key:",
      sorted(key[(key.TEST == "A08_DORMANT_VENDOR") & (key.VERDICT == "REAL")].LIFNR))

# A09 creator posted invoice
c = inv.merge(lfa1[["LIFNR", "ERNAM"]], on="LIFNR")
cmp("A09 creator posted invoice", pairs(c[c.USNAM == c.ERNAM]), "A09_SOD_CREATE_AND_POST")

# GR/IR sanity: open GR/IR balance per PO item should come only from timing (received not invoiced or the reverse)
grir = bseg[bseg.HKONT == "191100"]
print("GR/IR account balance:", round(grir.AMT.sum(), 2), "| BKPF document types:", bkpf.BLART.value_counts().to_dict())
