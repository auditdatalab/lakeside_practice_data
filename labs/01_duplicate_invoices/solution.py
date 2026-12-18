"""
Lab 1 test: duplicate vendor invoices SAP did not catch.

Built with AI and checked by an auditor against the answer key (ANSWER_KEY).
Reads BKPF, BSEG, LFA1, LFB1 and LFBK, prints the findings and the count after each
step, and saves lab1_duplicate_invoices.xlsx (sheets Summary, Details and Run log).
The Run log sheet records what ran, on which files, and the count after each step.
Run:  python duplicate_invoices_test.py FOLDER_WITH_THE_CSV_FILES
"""
import sys, os, re, hashlib, platform
from datetime import datetime, timezone
import pandas as pd

STARTED = datetime.now(timezone.utc)
STEPS = []   # (step, what the test did, count, unit) for the Run log sheet

# Settings you can change
WINDOW_DAYS = 90        # invoices dated at most this many days apart can be duplicates
RECURRING_MONTHS = 3    # a charge seen in at least this many months is a recurring charge (rent, lease, service)

IN = sys.argv[1] if len(sys.argv) > 1 else next((f for f in ("lakeside_practice_data/INPUTS", "INPUTS") if os.path.isdir(f)), "INPUTS")
rd = lambda n: pd.read_csv(os.path.join(IN, n + ".csv"), dtype=str, keep_default_na=False)
bkpf, bseg, lfa1, lfb1, lfbk = rd("BKPF"), rd("BSEG"), rd("LFA1"), rd("LFB1"), rd("LFBK")
# Learning version: built and checked only on the Lakeside practice data.
# The fingerprints below are the five Lakeside files as published on GitHub (line endings ignored).
LAKESIDE = {"BKPF": "d34f5f698d6956e75621a58e4b0d6550b8597dec2d2c3da876bcae8e1b29f111",
            "BSEG": "ddbc50ad0bbf76ab4fbedeb8fd83f2186871a1f6bffe4b526331dc452571b192",
            "LFA1": "5f359b531e84b273a6b5e5ee5ccbd5beaab1b5fe5894e72e385f4ea6142d447f",
            "LFB1": "a233f9e32f9abc4a3694d3c592d5d128451cfdad483b93fbadc414c6e7d8b05e",
            "LFBK": "54953d3ab0d15896399abede3354bd95da9e1926df8bf5a799dbdea9bab74e61"}
same = lambda n: hashlib.sha256(open(os.path.join(IN, n + ".csv"), "rb").read().replace(b"\r", b"")).hexdigest() == LAKESIDE[n]
IS_LAKESIDE = all(same(n) for n in LAKESIDE)
NOTICE = ("NOT VALIDATED FOR THESE FILES. This is the learning version of the Lab 1 test, built and checked only on the "
          "Lakeside practice data. It does not check your files, your settings or completeness, so its result on your own "
          "SAP data is not validated and is not fit for an audit file. A work kit for your own SAP data is in preparation: "
          "auditdatalab.com/lab1")
if not IS_LAKESIDE:
    print("=" * 100)
    print(NOTICE)
    print("=" * 100)
print("Read    rows per file: " + ", ".join(f"{n} {len(d):,}" for n, d in zip(["BKPF", "BSEG", "LFA1", "LFB1", "LFBK"], [bkpf, bseg, lfa1, lfb1, lfbk])))
bseg["WRBTR"] = bseg["WRBTR"].astype(float)
bkpf["BLDAT"] = pd.to_datetime(bkpf["BLDAT"])
K = ["BUKRS", "BELNR", "GJAHR"]

# Step 1: vendor lines of invoice document types KR and RE
v = bseg[bseg.KOART == "K"].merge(bkpf[K + ["BLART", "BLDAT", "CPUDT", "USNAM", "XBLNR", "WAERS", "STBLG"]], on=K)
v = v[v.BLART.isin(["KR", "RE"])].copy()
print("Step 1  vendor invoice lines (KR, RE):", len(v))
STEPS.append((1, "Vendor invoice lines of document types KR and RE (the population)", len(v), "lines"))
v1 = v.copy()

# Naive test for comparison: exact match on company code, vendor, amount and reference as stored
n = v.merge(v, on=["BUKRS", "LIFNR", "WRBTR", "WAERS", "XBLNR"])
n = n[n.BELNR_x < n.BELNR_y]
print("Naive   exact match pairs (vendor, amount, reference):", len(n))
naive_keys = set(zip(n.BUKRS, n.BELNR_x, n.BELNR_y))

# Step 2: drop reversed and reversal documents
v = v[v.STBLG == ""]
print("Step 2  after removing reversals:", len(v))
STEPS.append((2, "After removing reversed and reversal documents", len(v), "lines"))
# Step 3: drop credit notes
v = v[v.SHKZG != "S"]
print("Step 3  after removing credit notes:", len(v))
STEPS.append((3, "After removing credit notes", len(v), "lines"))

# Step 4: clean the reference; a reference without any digit (RENT, LEASE, blank) counts as empty
def clean(x):
    x = re.sub(r"[^0-9A-Z]", "", x.upper())
    x = x.replace("O", "0").lstrip("0")
    return x if re.search(r"\d", x) else ""
v["REF"] = v.XBLNR.map(clean)
print("Step 4  references cleaned:", len(v), "lines, of which without a usable reference:", int((v.REF == "").sum()))
STEPS.append((4, "References cleaned; lines without a usable reference", int((v.REF == "").sum()), "lines"))

# Step 5: supplier key, vendors linked by tax number or bank account (BANKS, BANKL, BANKN), transitive
parent = {l: l for l in lfa1.LIFNR}
def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[max(ra, rb)] = min(ra, rb)
lfbk["ACCOUNT"] = lfbk.BANKS + "|" + lfbk.BANKL + "|" + lfbk.BANKN
for col, df in (("STCD1", lfa1), ("ACCOUNT", lfbk)):
    for _, g in df[df[col] != ""].groupby(col):
        ls = list(g.LIFNR)
        for x in ls[1:]:
            union(ls[0], x)
v["SUPPLIER"] = v.LIFNR.map(find)
STEPS.append((5, "Vendor accounts linked to another account of the same supplier (tax number or bank account)", sum(find(l) != l for l in lfa1.LIFNR), "accounts"))

# Step 6: recurring charges. Same supplier, amount, currency and cleaned reference (empty counts too) in 3 or more
# calendar months. Expected rhythm: one invoice per month. A month with two or more invoices is an exception.
G = ["SUPPLIER", "WRBTR", "WAERS", "REF"]
v["MONTH"] = v.BLDAT.dt.strftime("%Y%m")
v["N_MONTHS"] = v.groupby(G).MONTH.transform("nunique")
v["IN_MONTH"] = v.groupby(G + ["MONTH"]).BELNR.transform("size")
v_all = v.copy()
rec = v[v.N_MONTHS >= RECURRING_MONTHS].copy()
v = v[v.N_MONTHS < RECURRING_MONTHS]
rec["CHECK"] = rec.IN_MONTH.map(lambda n: "Cleared: one invoice in the month" if n == 1 else "Exception: posted twice in the month")
ex = rec[rec.IN_MONTH > 1]
rp = ex.merge(ex, on=G + ["MONTH"])
rp = rp[(rp.BUKRS_x + rp.BELNR_x) < (rp.BUKRS_y + rp.BELNR_y)].copy()
rp["TYPE"] = "Recurring charge posted twice"
print(f"Step 6  recurring charges: {rec.groupby(G).ngroups} series with {len(rec)} invoices;"
      f" {int((rec.IN_MONTH == 1).sum())} invoices in months with one invoice (cleared),"
      f" {len(ex)} invoices in months posted twice = {len(rp)} pairs")
STEPS.append((6, f"Regular monthly charges set aside ({rec.groupby(G).ngroups} series); kept only where posted twice in one month", len(rec), "invoices"))

# Step 7: pairs with same supplier, amount, currency and cleaned reference (empty matches empty), invoice dates within WINDOW_DAYS
p = v.merge(v, on=["SUPPLIER", "WRBTR", "WAERS", "REF"])
p = p[(p.BUKRS_x + p.BELNR_x) < (p.BUKRS_y + p.BELNR_y)]
p = p[(p.BLDAT_x - p.BLDAT_y).abs().dt.days <= WINDOW_DAYS].copy()
p["TYPE"] = "Duplicate invoice"
print("Step 7  remaining lines:", len(v), f"| duplicate pairs within {WINDOW_DAYS} days:", len(p), "+ recurring exceptions:", len(rp), "=", len(p) + len(rp))
STEPS.append((7, f"Pairs with the same supplier, amount, currency and reference within {WINDOW_DAYS} days, plus monthly charges posted twice", len(p) + len(rp), "pairs"))
p = pd.concat([p, rp.drop(columns=[c for c in rp.columns if c not in p.columns])], ignore_index=True)

# Step 8: paid twice = both lines cleared by a payment document (KZ or ZP)
pay = set(zip(bkpf.loc[bkpf.BLART.isin(["KZ", "ZP"]), "BUKRS"], bkpf.loc[bkpf.BLART.isin(["KZ", "ZP"]), "BELNR"]))
p["PAID_X"] = [(b, a) in pay for b, a in zip(p.BUKRS_x, p.AUGBL_x)]
p["PAID_Y"] = [(b, a) in pay for b, a in zip(p.BUKRS_y, p.AUGBL_y)]
p["PAID_TWICE"] = p.PAID_X & p.PAID_Y
p["CLEARED_BOTH"] = (p.AUGBL_x != "") & (p.AUGBL_y != "")
p["IN_NAIVE"] = [(b, x, y) in naive_keys for b, x, y in zip(p.BUKRS_x, p.BELNR_x, p.BELNR_y)]
paid = p[p.PAID_TWICE]
print("Step 8  pairs paid twice:", len(paid), "| cleared both but not paid twice:", int((p.CLEARED_BOTH & ~p.PAID_TWICE).sum()))
STEPS.append((8, "Pairs where both invoices were paid", len(paid), "pairs"))
print("        paid pairs missed by the naive exact match:", int((~paid.IN_NAIVE).sum()))

# money paid more than once: per paid duplicate group, (documents in group minus 1) times the amount
docs = {}
for _, r in paid.iterrows():
    for s in ("x", "y"):
        docs[(r["BUKRS_" + s], r["BELNR_" + s])] = (r.SUPPLIER, r.REF, r.WRBTR, r.WAERS)
grp = pd.DataFrame([dict(k=k, g=g) for k, g in docs.items()])
over = grp.groupby("g").size().reset_index(name="n")
over["excess"] = (over.n - 1) * over.g.map(lambda t: t[2])
for cur, sub in over.groupby(over.g.map(lambda t: t[3])):
    print(f"        paid more than once: {cur} {sub.excess.sum():,.2f} in {len(sub)} groups "
          f"(largest group has {sub.n.max()} invoices)")

# Step 9: duplicate check flag
act = lfb1[lfb1.SPERR == ""].merge(lfa1[["LIFNR", "SPERR", "LOEVM"]], on="LIFNR", suffixes=("", "_A"))
act = act[(act.SPERR_A == "") & (act.LOEVM == "")]
noflag = set(zip(act.loc[act.REPRF == "", "LIFNR"], act.loc[act.REPRF == "", "BUKRS"]))
share = len(noflag) / len(act)
inv = [((r.LIFNR_x, r.BUKRS_x) in noflag) or ((r.LIFNR_y, r.BUKRS_y) in noflag) for r in paid.itertuples()]
STEPS.append((9, f"Active vendor records without SAP's duplicate check (LFB1 REPRF), of {len(act)}", len(noflag), "records"))
print(f"Step 9  active vendor records without duplicate check flag: {len(noflag)} of {len(act)} = {share:.1%};"
      f" paid pairs involving one: {sum(inv)}")

# Output: one case per group of matching invoices (pairs linked through shared invoices)
parent = {}
def root(x):
    while parent.setdefault(x, x) != x:
        x = parent[x]
    return x
for r in p.itertuples():
    parent[root((r.BUKRS_y, r.BELNR_y))] = root((r.BUKRS_x, r.BELNR_x))
keys = sorted(parent)
det = v_all.set_index(["BUKRS", "BELNR"]).loc[keys].reset_index()
det["GROUP"] = [root(k) for k in keys]
ctype = {}
for r in p.itertuples():
    ctype[root((r.BUKRS_x, r.BELNR_x))] = r.TYPE
det["TYPE"] = det.GROUP.map(ctype)
det = det.merge(lfa1[["LIFNR", "NAME1"]], on="LIFNR", how="left")
det = det.merge(lfb1[["LIFNR", "BUKRS", "REPRF"]], on=["LIFNR", "BUKRS"], how="left")
ptype = bkpf.set_index(["BUKRS", "BELNR"]).BLART.to_dict()
det["PAYMENT_TYPE"] = [ptype.get((b, a), "") if a else "" for b, a in zip(det.BUKRS, det.AUGBL)]
det["PAID"] = det.PAYMENT_TYPE.isin(["KZ", "ZP"])
# what happened to each invoice: paid, cleared with a supplier credit note, blocked for payment or still open
cn = bseg[bseg.KOART == "K"].merge(bkpf[K + ["BLART"]], on=K)
cn = set(zip(cn[cn.BLART == "KG"].BUKRS, cn[cn.BLART == "KG"].AUGBL))
def invoice_state(r):
    if r.PAID: return "paid"
    if r.AUGBL and (r.BUKRS, r.AUGBL) in cn: return "cleared with a supplier credit note, not paid"
    if r.AUGBL: return f"cleared without payment ({r.PAYMENT_TYPE})"
    if r.ZLSPR: return f"open, payment block {r.ZLSPR}"
    return "open, not blocked"
det["THIS_INVOICE"] = [invoice_state(r) for r in det.itertuples()]
NOT_PAID = {1: ("still open and not blocked", "Block before the next payment run"),
            2: ("on payment block", "Confirm, then reverse the copy before the block is lifted"),
            3: ("cleared without payment", "Check what it was cleared with"),
            4: ("already corrected with a credit note from the supplier", "")}
def case_status(states):
    if (states == "paid").sum() >= 2: return 0
    rest = states[states != "paid"]
    if (rest == "open, not blocked").any(): return 1
    if rest.str.startswith("open, payment block").any(): return 2
    if rest.str.startswith("cleared with a supplier credit note").all(): return 4
    return 3
status_text = lambda u: "Paid more than once" if u == 0 else "Posted twice, not paid twice: " + NOT_PAID[u][0] + (". " + NOT_PAID[u][1] if NOT_PAID[u][1] else "")
status = {grp: case_status(g.THIS_INVOICE) for grp, g in det.groupby("GROUP")}
cases = det.groupby("GROUP").agg(BUKRS=("BUKRS", "first"), VENDORS=("LIFNR", lambda x: ", ".join(sorted(set(x)))),
                                  NAMES=("NAME1", lambda x: ", ".join(sorted(set(x)))), REFERENCE=("REF", "first"),
                                  AMOUNT=("WRBTR", "first"), CURRENCY=("WAERS", "first"),
                                  INVOICES=("BELNR", "size"), PAID=("PAID", "sum"), TYPE=("TYPE", "first")).reset_index()
cases["EXCESS_PAID"] = (cases.PAID - 1).clip(lower=0) * cases.AMOUNT
cases["URGENCY"] = cases.GROUP.map(status)
cases["STATUS"] = cases.URGENCY.map(status_text)
# paid cases first (largest overpayment first), then the cases posted twice but not paid twice (most urgent first)
cases = cases.sort_values(["URGENCY", "EXCESS_PAID", "AMOUNT"], ascending=[True, False, False]).reset_index(drop=True)
cases["CASE"] = cases.index + 1
# supplier credit notes that refund a duplicate already paid twice: same supplier account, company code, amount and currency, dated after the invoices
kg = bseg[(bseg.KOART == "K") & (bseg.SHKZG == "S")].merge(bkpf[K + ["BLART", "BLDAT", "WAERS"]], on=K)
kg = kg[kg.BLART == "KG"]
refund = {}
for g in det[det.GROUP.isin(cases[cases.PAID >= 2].GROUP)].groupby("GROUP"):
    grp, inv = g
    hit = kg[kg.LIFNR.isin(inv.LIFNR) & (kg.BUKRS == inv.BUKRS.iloc[0]) & (kg.WRBTR == inv.WRBTR.iloc[0])
             & (kg.WAERS == inv.WAERS.iloc[0]) & (kg.BLDAT > inv.BLDAT.max())]
    if len(hit):
        refund[grp] = hit.sort_values("BLDAT").BELNR.iloc[0]
cases["REFUND_CREDIT_NOTE"] = cases.GROUP.map(refund).fillna("")
cases["REFUNDED"] = [a if r else 0.0 for a, r in zip(cases.AMOUNT, cases.REFUND_CREDIT_NOTE)]
det["CASE"] = det.GROUP.map(dict(zip(cases.GROUP, cases.CASE)))
det = det.sort_values(["CASE", "BLDAT", "BELNR"])
det["BLDAT"] = det.BLDAT.dt.date
det["CPUDT"] = pd.to_datetime(det.CPUDT).dt.date
summary = cases[["CASE", "TYPE", "STATUS", "BUKRS", "VENDORS", "NAMES", "REFERENCE", "AMOUNT", "CURRENCY", "INVOICES", "PAID", "EXCESS_PAID"]]
details = det[["CASE", "TYPE", "BUKRS", "LIFNR", "NAME1", "BELNR", "BLART", "BLDAT", "CPUDT", "USNAM", "XBLNR", "REF",
               "WRBTR", "WAERS", "AUGBL", "PAYMENT_TYPE", "REPRF"]].rename(columns={"REF": "XBLNR_CLEANED"})
print(f"Output  {len(summary)} cases with {len(details)} invoices; excess paid "
      + ", ".join(f"{c} {x:,.2f}" for c, x in summary.groupby("CURRENCY").EXCESS_PAID.sum().items()))

# Reconciliation: every exact match pair of the naive test gets exactly one reason, so nothing disappears silently
pk = lambda b1, x, b2, y: (b1 + x, b2 + y) if b1 + x < b2 + y else (b2 + y, b1 + x)
final = {pk(r.BUKRS_x, r.BELNR_x, r.BUKRS_y, r.BELNR_y) for r in p.itertuples()}
rec_keys = set(zip(rec.BUKRS, rec.BELNR))
rec_ex = {pk(r.BUKRS_x, r.BELNR_x, r.BUKRS_y, r.BELNR_y) for r in rp.itertuples()}
n1 = v1.merge(v1, on=["BUKRS", "LIFNR", "WRBTR", "WAERS", "XBLNR"])
n1 = n1[n1.BELNR_x < n1.BELNR_y]
def reason(r):
    a, b = (r.BUKRS, r.BELNR_x), (r.BUKRS, r.BELNR_y)
    k = pk(r.BUKRS, r.BELNR_x, r.BUKRS, r.BELNR_y)
    if r.STBLG_x or r.STBLG_y:
        return "Reversed or reversal document"
    if r.SHKZG_x == "S" or r.SHKZG_y == "S":
        return "Credit note"
    if a in rec_keys and b in rec_keys:
        return "Recurring charge posted twice in one month (exception)" if k in rec_ex else "Recurring charge, one invoice per month (cleared)"
    if k in final:
        return "Duplicate invoice"
    return f"Invoice dates more than {WINDOW_DAYS} days apart"
n1["REASON"] = [reason(r) for r in n1.itertuples()]
order = ["Reversed or reversal document", "Credit note", "Recurring charge, one invoice per month (cleared)",
         "Recurring charge posted twice in one month (exception)", f"Invoice dates more than {WINDOW_DAYS} days apart", "Duplicate invoice"]
cnt = n1.REASON.value_counts()
naive_found = {pk(r.BUKRS, r.BELNR_x, r.BUKRS, r.BELNR_y) for r in n1.itertuples()}
missed = len(final - naive_found)
recon = [("Exact match pairs (naive test: same company code, vendor, amount and reference as stored)", len(n1))]
recon += [("  " + o, int(cnt.get(o, 0))) for o in order]
recon += [("Duplicate pairs the exact match missed (reference typed differently, or a second vendor account)", missed),
          ("Duplicate pairs reported (exceptions plus duplicates plus missed)", int(cnt.get(order[3], 0)) + int(cnt.get(order[5], 0)) + missed)]
recon = pd.DataFrame(recon, columns=["LINE", "PAIRS"])
assert sum(cnt.get(o, 0) for o in order) == len(n1) and recon.PAIRS.iloc[-1] == len(p)
print("Reconciliation of the naive test:")
for r in recon.itertuples():
    print(f"        {r.PAIRS:>6,}  {r.LINE}")

# Recurring sheet: one row per recurring charge, the evidence for clearing it
rec = rec.merge(lfa1[["LIFNR", "NAME1"]], on="LIFNR", how="left")
recur = rec.groupby(G).agg(BUKRS=("BUKRS", "first"), VENDORS=("LIFNR", lambda x: ", ".join(sorted(set(x)))),
                           NAMES=("NAME1", lambda x: ", ".join(sorted(set(x)))), XBLNR=("XBLNR", "first"),
                           FIRST_MONTH=("MONTH", "min"), LAST_MONTH=("MONTH", "max"), MONTHS=("MONTH", "nunique"),
                           INVOICES=("BELNR", "size")).reset_index()
recur["MONTHS_POSTED_TWICE"] = recur.INVOICES - recur.MONTHS
for c in ("FIRST_MONTH", "LAST_MONTH"):
    recur[c] = pd.to_datetime(recur[c] + "01", format="%Y%m%d").dt.strftime("%b %Y")
recur["RESULT"] = recur.MONTHS_POSTED_TWICE.map(lambda n: "Cleared: one invoice per month" if n == 0 else "Exception: see Summary")
recur = recur.sort_values(["MONTHS_POSTED_TWICE", "BUKRS", "VENDORS"], ascending=[False, True, True]).reset_index(drop=True)
recur["CASE"] = recur.index + 1
recur = recur[["CASE", "RESULT", "BUKRS", "VENDORS", "NAMES", "XBLNR", "REF", "WRBTR", "WAERS", "FIRST_MONTH", "LAST_MONTH",
               "MONTHS", "INVOICES", "MONTHS_POSTED_TWICE"]].rename(columns={"REF": "XBLNR_CLEANED"})
print(f"        recurring charges: {len(recur)}, of which cleared: {int((recur.MONTHS_POSTED_TWICE == 0).sum())}")

# What SAP's own duplicate check would do with each case.
# SAP's standard check (vendor flag LFB1 REPRF) looks for an earlier invoice with the same company code, vendor,
# currency, invoice date and reference, typed exactly the same. Each later invoice of a case is compared with the first.
tax = lfa1.set_index("LIFNR").STCD1.to_dict()
fmt = lambda d: pd.Timestamp(d).strftime("%d %b %Y")
flag = lambda x: "" if pd.isna(x) else x
andlist = lambda xs: " and ".join(xs) if len(xs) < 3 else ", ".join(xs[:-1]) + " and " + xs[-1]
def sap_view(g):
    first, off, diff = g.iloc[0], False, {}
    for r in g.iloc[1:].itertuples():
        d = []
        if flag(r.REPRF) == "" or flag(first.REPRF) == "":
            off = True
        if r.LIFNR != first.LIFNR:
            d.append("vendor account")
        if r.XBLNR != first.XBLNR:
            d.append("reference")
        if r.BLDAT != first.BLDAT:
            d.append("invoice date")
        diff[r.Index] = ", ".join(d) if d else "nothing: an exact copy"
    why = []
    accounts, refs, dates = list(dict.fromkeys(g.LIFNR)), list(dict.fromkeys(g.XBLNR)), list(dict.fromkeys(g.BLDAT))
    if len(dates) > 1:
        why.append("invoice date differs (" + andlist([fmt(x) for x in dates]) + ")")
    if len(refs) > 1:
        why.append("reference typed differently (" + andlist([f'"{x}"' for x in refs]) + ")")
    if len(accounts) > 1:
        link = "same tax number" if len({tax.get(x) for x in accounts}) == 1 and tax.get(accounts[0]) else "same bank account"
        why.append(f"one supplier, {len(accounts)} vendor accounts ({andlist(accounts)}, {link})")
    if off and not why:
        text = "Check switched off. Otherwise an exact copy: SAP would have caught it."
    elif off:
        text = "Check switched off. Even with it on, SAP would miss it: " + "; ".join(why) + "."
    else:
        text = "Check on, but " + "; ".join(why) + "."
    group = "Missed even with the check on" if why else "Check switched off"
    return group, text.strip(), diff
view = {}
diffs = {}
for case, g in det.groupby("CASE", sort=True):
    grp, why, diff = sap_view(g)
    view[case] = (grp, why)
    diffs.update(diff)
cases["SAP_CHECK"] = cases.CASE.map(lambda c: view[c][0])
cases["WHY_SAP_DID_NOT_STOP_IT"] = cases.CASE.map(lambda c: view[c][1])
cases["CHECK_ON"] = cases.CASE.map(lambda c: "off" if view[c][1].startswith("Check switched off") else "on")
det["VENDOR_ERDAT"] = pd.to_datetime(det.LIFNR.map(lfa1.set_index("LIFNR").ERDAT)).dt.date
det["DIFFERS_FROM_FIRST_INVOICE"] = [diffs.get(i, "first invoice of the case") for i in det.index]

paid_cases = cases[cases.PAID >= 2]
eur = lambda df: ", ".join(f"{c} {x:,.2f}" for c, x in df.groupby("CURRENCY").EXCESS_PAID.sum().items() if x > 0) or "nothing"
print()
print("FINDINGS")
print(f"The test found {len(cases)} potential duplicate cases ({len(det)} invoices). {len(paid_cases)} were paid more than once: {eur(paid_cases)} too much.")
print("SAP's own duplicate check compares company code, vendor, currency, invoice date and reference, typed exactly the same,")
print("and only for vendors where the check is switched on (LFB1 REPRF). It stopped none of these cases:")
for grp, label in (("Check switched off", "SAP would have caught them, but its check is switched off for these vendors"),
                   ("Missed even with the check on", "slip through SAP's check even when it is switched on")):
    sub = cases[cases.SAP_CHECK == grp]
    print(f"  {len(sub):>3} cases, {eur(sub[sub.PAID >= 2])} paid more than once: {label}")
on = cases[cases.SAP_CHECK == "Missed even with the check on"].WHY_SAP_DID_NOT_STOP_IT
for key, label in (("invoice date differs", "the invoice date differs"), ("reference typed differently", "the reference is typed differently"),
                   ("vendor accounts (", "the same supplier has two vendor accounts")):
    print(f"        {int(on.str.contains(key, regex=False).sum()):>3} of them because {label}")
print("        (a case can have more than one reason)")
unpaid = cases[cases.URGENCY > 0]
if len(unpaid):
    print(f"The other {len(unpaid)} cases were posted twice but not paid twice:")
    for u, n in unpaid.URGENCY.value_counts().sort_index().items():
        print(f"  {n:>3} {NOT_PAID[u][0]}" + (f": {NOT_PAID[u][1][0].lower() + NOT_PAID[u][1][1:]}" if NOT_PAID[u][1] else ""))
cred = cases[cases.REFUNDED > 0]
if len(cred):
    rest = ", ".join(f"{c} {x:,.2f}" for c, x in (paid_cases.groupby("CURRENCY").EXCESS_PAID.sum()
                                                  .sub(cred.groupby("CURRENCY").REFUNDED.sum(), fill_value=0)).items() if x > 0)
    print(f"Of the money paid more than once, the suppliers have already credited {len(cred)} cases with a credit note: "
          + ", ".join(f"{c} {x:,.2f}" for c, x in cred.groupby("CURRENCY").REFUNDED.sum().items()) + f". Still to recover: {rest}.")
print("All cases are potential duplicates: confirm each one with accounts payable before you report it.")
if not IS_LAKESIDE:
    print()
    print(NOTICE)

cases = cases.sort_values("CASE")
summary = cases[["CASE", "WHY_SAP_DID_NOT_STOP_IT", "CHECK_ON", "NAMES", "EXCESS_PAID", "STATUS", "REFUNDED", "REFUND_CREDIT_NOTE", "AMOUNT", "CURRENCY", "VENDORS", "BUKRS", "INVOICES", "PAID", "TYPE"]].rename(columns={
    "SAP_CHECK": "SAP STANDARD CHECK", "CHECK_ON": "SAP CHECK FOR THIS VENDOR", "WHY_SAP_DID_NOT_STOP_IT": "WHY SAP DID NOT STOP IT", "NAMES": "SUPPLIER", "VENDORS": "VENDOR ACCOUNTS (LIFNR)",
    "STATUS": "PAYMENT STATUS", "REFUNDED": "CREDITED BY THE SUPPLIER", "REFUND_CREDIT_NOTE": "SUPPLIER CREDIT NOTE (BELNR)", "BUKRS": "COMPANY CODE", "AMOUNT": "AMOUNT", "INVOICES": "INVOICES", "PAID": "INVOICES PAID", "EXCESS_PAID": "PAID MORE THAN ONCE"})
details = det[["CASE", "DIFFERS_FROM_FIRST_INVOICE", "BUKRS", "LIFNR", "NAME1", "REPRF", "BELNR",
    "BLART", "BLDAT", "XBLNR", "WRBTR", "WAERS", "THIS_INVOICE", "ZLSPR", "AUGBL", "PAYMENT_TYPE", "CPUDT", "USNAM", "VENDOR_ERDAT"]].rename(columns={
    "VENDOR_ERDAT": "VENDOR CREATED ON (ERDAT)",
    "THIS_INVOICE": "THIS INVOICE", "ZLSPR": "PAYMENT BLOCK (ZLSPR)",
    "DIFFERS_FROM_FIRST_INVOICE": "DIFFERS FROM THE FIRST INVOICE", "BUKRS": "COMPANY CODE (BUKRS)",
    "LIFNR": "VENDOR (LIFNR)", "NAME1": "NAME", "REPRF": "DUPLICATE CHECK (REPRF)", "BELNR": "DOCUMENT (BELNR)", "BLART": "TYPE (BLART)",
    "BLDAT": "INVOICE DATE (BLDAT)", "XBLNR": "REFERENCE (XBLNR)", "WRBTR": "AMOUNT (WRBTR)", "WAERS": "CURRENCY (WAERS)",
    "AUGBL": "CLEARING DOCUMENT (AUGBL)", "PAYMENT_TYPE": "CLEARING TYPE", "CPUDT": "ENTERED ON (CPUDT)", "USNAM": "ENTERED BY (USNAM)"})
details["DUPLICATE CHECK (REPRF)"] = details["DUPLICATE CHECK (REPRF)"].map(lambda x: "off" if flag(x) == "" else "on")
details = details[["CASE", "NAME", "COMPANY CODE (BUKRS)", "VENDOR (LIFNR)", "CURRENCY (WAERS)", "INVOICE DATE (BLDAT)", "REFERENCE (XBLNR)",
                   "AMOUNT (WRBTR)", "DUPLICATE CHECK (REPRF)", "DIFFERS FROM THE FIRST INVOICE", "THIS INVOICE", "PAYMENT BLOCK (ZLSPR)", "DOCUMENT (BELNR)", "TYPE (BLART)",
                   "CLEARING DOCUMENT (AUGBL)", "CLEARING TYPE", "ENTERED ON (CPUDT)", "ENTERED BY (USNAM)", "VENDOR CREATED ON (ERDAT)"]]
order = {c: i for i, c in enumerate(summary.CASE)}
details = details.sort_values(["CASE"], key=lambda s: s.map(order), kind="stable")

from openpyxl.styles import PatternFill, Font, Alignment
OUT = "lab1_duplicate_invoices.xlsx"
with pd.ExcelWriter(OUT, engine="openpyxl") as xl:
    summary.to_excel(xl, sheet_name="Summary", index=False)
    details.to_excel(xl, sheet_name="Details", index=False)
    shade = PatternFill("solid", start_color="F3E6DF")
    for name, df in (("Summary", summary), ("Details", details)):
        ws = xl.sheets[name]
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = ws.dimensions
        for cell in ws[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", start_color="C4613A")
            cell.alignment = Alignment(wrap_text=True, vertical="top")
        for i, col in enumerate(df.columns, 1):
            width = max(len(str(col)) // 2, *(len(str(x)) for x in df[col])) + 2
            ws.column_dimensions[ws.cell(1, i).column_letter].width = 60 if col == "WHY SAP DID NOT STOP IT" else min(width, 40)
        shaded, last = False, None
        for row, case in enumerate(df.CASE, 2):
            if case != last:
                shaded, last = not shaded, case
            for cell in ws[row]:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
                if isinstance(cell.value, float):
                    cell.number_format = "#,##0.00"
                if shaded:
                    cell.fill = shade
    # Run log: what ran, on which files, the count after each step and the result
    FINISHED = datetime.now(timezone.utc)
    me = os.path.abspath(sys.argv[0]) if os.path.isfile(sys.argv[0]) else __file__
    fp = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
    rows = [("RUN", None, None, None),
            ("", "Test", "Lab 1: Duplicate vendor invoices", None),
            ("", "Script", os.path.basename(me), None),
            ("", "Script fingerprint (SHA256)", fp(me), None),
            ("", "Run started (UTC)", STARTED.strftime("%d %b %Y %H:%M:%S"), None),
            ("", "Run finished (UTC)", FINISHED.strftime("%d %b %Y %H:%M:%S"), None),
            ("", "Software", f"Python {platform.python_version()}, pandas {pd.__version__}", None),
            ("", "Settings", f"WINDOW_DAYS = {WINDOW_DAYS}, RECURRING_MONTHS = {RECURRING_MONTHS}", None),
            ("", "Input folder", IN, None),
            (None, None, None, None),
            ("INPUT FILES", "FILE", "ROWS READ", "SHA256 FINGERPRINT")]
    for n, d in zip(["BKPF", "BSEG", "LFA1", "LFB1", "LFBK"], [bkpf, bseg, lfa1, lfb1, lfbk]):
        rows.append(("", n + ".csv", len(d), fp(os.path.join(IN, n + ".csv"))))
    rows += [(None, None, None, None), ("STEPS", "WHAT THE TEST DID", "COUNT", "UNIT")]
    rows += [(n, t, c, u) for n, t, c, u in STEPS]
    rows += [(None, None, None, None), ("RESULT", "FIGURE", "VALUE", "UNIT")]
    res = [("Potential duplicate cases", len(cases), "cases"), ("Invoices in these cases", len(det), "invoices"),
           ("Cases paid more than once", len(paid_cases), "cases")]
    for cur, x in paid_cases.groupby("CURRENCY").EXCESS_PAID.sum().items():
        cr = float(cases.loc[cases.CURRENCY == cur, "REFUNDED"].sum())
        res += [("Paid more than once", round(x, 2), cur), ("Already credited by the suppliers", round(cr, 2), cur),
                ("Still to recover", round(x - cr, 2), cur)]
    res += [("Cases SAP would have caught if its check had been on (exact copies)", int((cases.SAP_CHECK == "Check switched off").sum()), "cases"),
            ("Cases that slip through SAP's check even when it is on", int((cases.SAP_CHECK == "Missed even with the check on").sum()), "cases"),
            ("Cases posted twice but not paid twice", int((cases.URGENCY > 0).sum()), "cases")]
    res += [("  " + NOT_PAID[u][0], int(n), "cases") for u, n in cases[cases.URGENCY > 0].URGENCY.value_counts().sort_index().items()]
    rows += [("", f, v, u) for f, v, u in res]
    ws = xl.book.create_sheet("Run log")
    if not IS_LAKESIDE:
        rows.insert(0, ("NOTICE", NOTICE, None, None))
        nw = xl.book.create_sheet("NOT VALIDATED", 0)
        nw.column_dimensions["A"].width = 110
        nw["A1"] = NOTICE
        nw["A1"].font = Font(bold=True, color="C4613A", size=13)
        nw["A1"].alignment = Alignment(wrap_text=True, vertical="top")
        nw.row_dimensions[1].height = 90
        xl.book.active = 0
    WIDTH = {1: 12, 2: 52, 3: 13, 4: 60}
    section = None
    for r, row in enumerate(rows, 1):
        if row[0] in ("RUN", "INPUT FILES", "STEPS", "RESULT", "NOTICE"):
            section = row[0]
        merge = section == "RUN" and row[0] != "RUN" and row[1] is not None
        lines = 1
        for c, val in enumerate(row, 1):
            if val is None:
                continue
            cell = ws.cell(r, c, val)
            fingerprint = isinstance(val, str) and len(val) == 64 and re.fullmatch(r"[0-9a-f]+", val) is not None
            if isinstance(val, (int, float)) and not isinstance(val, bool):
                align = "center" if c == 1 else "right"
            else:
                align = None
            cell.alignment = Alignment(wrap_text=not fingerprint, vertical="top", horizontal=align, indent=1 if c == 4 else 0)
            if fingerprint:
                cell.font = Font(size=9)
            if isinstance(val, float):
                cell.number_format = "#,##0.00"
            elif isinstance(val, int) and not isinstance(val, bool):
                cell.number_format = "#,##0"
            if isinstance(val, str) and not fingerprint:
                room = WIDTH[3] + WIDTH[4] if merge and c == 3 else WIDTH[c]
                lines = max(lines, -(-len(val) // int(room * 1.3)))
        if merge:
            ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=4)
        if lines > 1:
            ws.row_dimensions[r].height = 14 * lines
        if row[0] in ("RUN", "INPUT FILES", "STEPS", "RESULT"):
            for c in range(1, 5):
                ws.cell(r, c).font = Font(bold=True, color="FFFFFF")
                ws.cell(r, c).fill = PatternFill("solid", start_color="C4613A")
    for c, w in WIDTH.items():
        ws.column_dimensions["ABCD"[c - 1]].width = w
print("Saved", OUT)
