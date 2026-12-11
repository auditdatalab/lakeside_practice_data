"""
Lab 1 ready test: duplicate vendor invoices SAP did not catch.

Follows the rules of the Lab 1 prompt (prompt.md) and is checked against the answer key.
Reads BKPF, BSEG, LFA1, LFB1 and LFBK, prints the findings and the count after each
step, and saves lab1_duplicate_invoices.xlsx (sheets Summary, Details, Recurring, Reconciliation).
Run:  python duplicate_invoices_test.py FOLDER_WITH_THE_CSV_FILES
"""
import sys, os, re
import pandas as pd

IN = sys.argv[1] if len(sys.argv) > 1 else next((f for f in ("lakeside_practice_data/INPUTS", "INPUTS") if os.path.isdir(f)), "INPUTS")
rd = lambda n: pd.read_csv(os.path.join(IN, n + ".csv"), dtype=str, keep_default_na=False)
bkpf, bseg, lfa1, lfb1, lfbk = rd("BKPF"), rd("BSEG"), rd("LFA1"), rd("LFB1"), rd("LFBK")
print("Read    rows per file: " + ", ".join(f"{n} {len(d):,}" for n, d in zip(["BKPF", "BSEG", "LFA1", "LFB1", "LFBK"], [bkpf, bseg, lfa1, lfb1, lfbk])))
bseg["WRBTR"] = bseg["WRBTR"].astype(float)
bkpf["BLDAT"] = pd.to_datetime(bkpf["BLDAT"])
K = ["BUKRS", "BELNR", "GJAHR"]

# Step 1: vendor lines of invoice document types KR and RE
v = bseg[bseg.KOART == "K"].merge(bkpf[K + ["BLART", "BLDAT", "CPUDT", "USNAM", "XBLNR", "WAERS", "STBLG"]], on=K)
v = v[v.BLART.isin(["KR", "RE"])].copy()
print("Step 1  vendor invoice lines (KR, RE):", len(v))
v1 = v.copy()

# Naive test for comparison: exact match on company code, vendor, amount and reference as stored
n = v.merge(v, on=["BUKRS", "LIFNR", "WRBTR", "WAERS", "XBLNR"])
n = n[n.BELNR_x < n.BELNR_y]
print("Naive   exact match pairs (vendor, amount, reference):", len(n))
naive_keys = set(zip(n.BUKRS, n.BELNR_x, n.BELNR_y))

# Step 2: drop reversed and reversal documents
v = v[v.STBLG == ""]
print("Step 2  after removing reversals:", len(v))
# Step 3: drop credit notes
v = v[v.SHKZG != "S"]
print("Step 3  after removing credit notes:", len(v))

# Step 4: clean the reference; a reference without any digit (RENT, LEASE, blank) counts as empty
def clean(x):
    x = re.sub(r"[^0-9A-Z]", "", x.upper())
    x = x.replace("O", "0").lstrip("0")
    return x if re.search(r"\d", x) else ""
v["REF"] = v.XBLNR.map(clean)
print("Step 4  references cleaned:", len(v), "lines, of which without a usable reference:", int((v.REF == "").sum()))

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

# Step 6: recurring charges. Same supplier, amount, currency and cleaned reference (empty counts too) in 3 or more
# calendar months. Expected rhythm: one invoice per month. A month with two or more invoices is an exception.
G = ["SUPPLIER", "WRBTR", "WAERS", "REF"]
v["MONTH"] = v.BLDAT.dt.strftime("%Y%m")
v["N_MONTHS"] = v.groupby(G).MONTH.transform("nunique")
v["IN_MONTH"] = v.groupby(G + ["MONTH"]).BELNR.transform("size")
v_all = v.copy()
rec = v[v.N_MONTHS >= 3].copy()
v = v[v.N_MONTHS < 3]
rec["CHECK"] = rec.IN_MONTH.map(lambda n: "Cleared: one invoice in the month" if n == 1 else "Exception: posted twice in the month")
ex = rec[rec.IN_MONTH > 1]
rp = ex.merge(ex, on=G + ["MONTH"])
rp = rp[(rp.BUKRS_x + rp.BELNR_x) < (rp.BUKRS_y + rp.BELNR_y)].copy()
rp["TYPE"] = "Recurring charge posted twice"
print(f"Step 6  recurring charges: {rec.groupby(G).ngroups} series with {len(rec)} invoices;"
      f" {int((rec.IN_MONTH == 1).sum())} invoices in months with one invoice (cleared),"
      f" {len(ex)} invoices in months posted twice = {len(rp)} pairs")

# Step 7: pairs with same supplier, amount, currency and cleaned reference (empty matches empty), invoice dates within 90 days
p = v.merge(v, on=["SUPPLIER", "WRBTR", "WAERS", "REF"])
p = p[(p.BUKRS_x + p.BELNR_x) < (p.BUKRS_y + p.BELNR_y)]
p = p[(p.BLDAT_x - p.BLDAT_y).abs().dt.days <= 90].copy()
p["TYPE"] = "Duplicate invoice"
print("Step 7  remaining lines:", len(v), "| duplicate pairs within 90 days:", len(p), "+ recurring exceptions:", len(rp), "=", len(p) + len(rp))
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
cases = det.groupby("GROUP").agg(BUKRS=("BUKRS", "first"), VENDORS=("LIFNR", lambda x: ", ".join(sorted(set(x)))),
                                  NAMES=("NAME1", lambda x: ", ".join(sorted(set(x)))), REFERENCE=("REF", "first"),
                                  AMOUNT=("WRBTR", "first"), CURRENCY=("WAERS", "first"),
                                  INVOICES=("BELNR", "size"), PAID=("PAID", "sum"), TYPE=("TYPE", "first")).reset_index()
cases["EXCESS_PAID"] = (cases.PAID - 1).clip(lower=0) * cases.AMOUNT
cases["STATUS"] = cases.PAID.map(lambda n: "Paid more than once" if n >= 2 else "Not paid twice")
cases = cases.sort_values(["EXCESS_PAID", "AMOUNT"], ascending=False).reset_index(drop=True)
cases["CASE"] = cases.index + 1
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
    return "Invoice dates more than 90 days apart"
n1["REASON"] = [reason(r) for r in n1.itertuples()]
order = ["Reversed or reversal document", "Credit note", "Recurring charge, one invoice per month (cleared)",
         "Recurring charge posted twice in one month (exception)", "Invoice dates more than 90 days apart", "Duplicate invoice"]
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

# Findings, case level, in plain words
paid_cases = cases[cases.PAID >= 2]
exc = paid_cases.groupby("CURRENCY").EXCESS_PAID.sum()
off = set(det[det.REPRF.fillna("") == ""].GROUP)
same = (det.LIFNR + "|" + det.XBLNR).groupby(det.GROUP).nunique() == 1
explained = sum(int(cnt.get(o, 0)) for o in order[:3])
print()
print("FINDINGS (potential duplicates: confirm each case with accounts payable before you report it)")
print(f"  Potential duplicate cases                               {len(cases):,} ({len(det):,} invoices)")
print(f"  Cases paid more than once                               {len(paid_cases):,}")
print(f"  Amount paid more than once                              " + ", ".join(f"{c} {x:,.2f}" for c, x in exc.items()))
print(f"  Paid cases a simple exact match would have missed       {int((~paid_cases.GROUP.map(same)).sum())}")
print(f"  Paid cases at a vendor with SAP's duplicate check off   {int(paid_cases.GROUP.isin(off).sum())} of {len(paid_cases)}")
print(f"  Exact matches explained and cleared                     {explained:,} of {len(n1):,} (reversals, credit notes, monthly charges)")

from openpyxl.styles import PatternFill, Font
OUT = "lab1_duplicate_invoices.xlsx"
with pd.ExcelWriter(OUT, engine="openpyxl") as xl:
    summary.to_excel(xl, sheet_name="Summary", index=False)
    details.to_excel(xl, sheet_name="Details", index=False)
    recur.to_excel(xl, sheet_name="Recurring", index=False)
    recon.to_excel(xl, sheet_name="Reconciliation", index=False)
    shade = PatternFill("solid", start_color="F3E6DF")
    for name, df in (("Reconciliation", recon), ("Summary", summary), ("Details", details), ("Recurring", recur)):
        ws = xl.sheets[name]
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for cell in ws[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", start_color="C4613A")
        for i, col in enumerate(df.columns, 1):
            width = max(len(str(col)), *(len(str(x)) for x in df[col])) + 2
            ws.column_dimensions[ws.cell(1, i).column_letter].width = min(width, 95 if name == "Reconciliation" else 45)
        for row, case in enumerate(df.CASE if "CASE" in df else [], 2):
            if case % 2 == 0:
                for cell in ws[row]:
                    cell.fill = shade
print("Saved", OUT)
