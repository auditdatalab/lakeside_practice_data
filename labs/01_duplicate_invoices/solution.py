"""
Reference solution for Lab 1: duplicate vendor invoices SAP did not catch.

Follows the eight rules of the Lab 1 prompt exactly, prints the count after
each step and writes reference_duplicates.xlsx (sheets Summary and Details). Run:  python labs/01_duplicate_invoices/solution.py INPUTS
"""
import sys, os, re
import pandas as pd

IN = sys.argv[1] if len(sys.argv) > 1 else "INPUTS"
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

# Step 4: clean the reference
def clean(x):
    x = re.sub(r"[^0-9A-Z]", "", x.upper())
    x = x.replace("O", "0")
    return x.lstrip("0")
v["REF"] = v.XBLNR.map(clean)
aside = v[~v.REF.str.contains(r"\d")]
v = v[v.REF.str.contains(r"\d")]
print("Step 4  lines set aside (blank or generic reference):", len(aside), " remaining:", len(v))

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

# Step 6: pairs with same supplier, amount, currency and cleaned reference, invoice dates within 90 days
p = v.merge(v, on=["SUPPLIER", "WRBTR", "WAERS", "REF"])
p = p[(p.BUKRS_x + p.BELNR_x) < (p.BUKRS_y + p.BELNR_y)]
p = p[(p.BLDAT_x - p.BLDAT_y).abs().dt.days <= 90].copy()
print("Step 6  duplicate pairs after cleaning, grouping and filters:", len(p))

# Step 7: paid twice = both lines cleared by a payment document (KZ or ZP)
pay = set(zip(bkpf.loc[bkpf.BLART.isin(["KZ", "ZP"]), "BUKRS"], bkpf.loc[bkpf.BLART.isin(["KZ", "ZP"]), "BELNR"]))
p["PAID_X"] = [(b, a) in pay for b, a in zip(p.BUKRS_x, p.AUGBL_x)]
p["PAID_Y"] = [(b, a) in pay for b, a in zip(p.BUKRS_y, p.AUGBL_y)]
p["PAID_TWICE"] = p.PAID_X & p.PAID_Y
p["CLEARED_BOTH"] = (p.AUGBL_x != "") & (p.AUGBL_y != "")
p["IN_NAIVE"] = [(b, x, y) in naive_keys for b, x, y in zip(p.BUKRS_x, p.BELNR_x, p.BELNR_y)]
paid = p[p.PAID_TWICE]
print("Step 7  pairs paid twice:", len(paid), "| cleared both but not paid twice:", int((p.CLEARED_BOTH & ~p.PAID_TWICE).sum()))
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

# Step 8: duplicate check flag
act = lfb1[lfb1.SPERR == ""].merge(lfa1[["LIFNR", "SPERR", "LOEVM"]], on="LIFNR", suffixes=("", "_A"))
act = act[(act.SPERR_A == "") & (act.LOEVM == "")]
noflag = set(zip(act.loc[act.REPRF == "", "LIFNR"], act.loc[act.REPRF == "", "BUKRS"]))
share = len(noflag) / len(act)
inv = [((r.LIFNR_x, r.BUKRS_x) in noflag) or ((r.LIFNR_y, r.BUKRS_y) in noflag) for r in paid.itertuples()]
print(f"Step 8  active vendor records without duplicate check flag: {len(noflag)} of {len(act)} = {share:.1%};"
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
det = v.set_index(["BUKRS", "BELNR"]).loc[keys].reset_index()
det["GROUP"] = [root(k) for k in keys]
det = det.merge(lfa1[["LIFNR", "NAME1"]], on="LIFNR", how="left")
det = det.merge(lfb1[["LIFNR", "BUKRS", "REPRF"]], on=["LIFNR", "BUKRS"], how="left")
ptype = bkpf.set_index(["BUKRS", "BELNR"]).BLART.to_dict()
det["PAYMENT_TYPE"] = [ptype.get((b, a), "") if a else "" for b, a in zip(det.BUKRS, det.AUGBL)]
det["PAID"] = det.PAYMENT_TYPE.isin(["KZ", "ZP"])
cases = det.groupby("GROUP").agg(BUKRS=("BUKRS", "first"), VENDORS=("LIFNR", lambda x: ", ".join(sorted(set(x)))),
                                  NAMES=("NAME1", lambda x: ", ".join(sorted(set(x)))), REFERENCE=("REF", "first"),
                                  AMOUNT=("WRBTR", "first"), CURRENCY=("WAERS", "first"),
                                  INVOICES=("BELNR", "size"), PAID=("PAID", "sum")).reset_index()
cases["EXCESS_PAID"] = (cases.PAID - 1).clip(lower=0) * cases.AMOUNT
cases["STATUS"] = cases.PAID.map(lambda n: "Paid more than once" if n >= 2 else "Not paid twice")
cases = cases.sort_values(["EXCESS_PAID", "AMOUNT"], ascending=False).reset_index(drop=True)
cases["CASE"] = cases.index + 1
det["CASE"] = det.GROUP.map(dict(zip(cases.GROUP, cases.CASE)))
det = det.sort_values(["CASE", "BLDAT", "BELNR"])
det["BLDAT"] = det.BLDAT.dt.date
det["CPUDT"] = pd.to_datetime(det.CPUDT).dt.date
summary = cases[["CASE", "STATUS", "BUKRS", "VENDORS", "NAMES", "REFERENCE", "AMOUNT", "CURRENCY", "INVOICES", "PAID", "EXCESS_PAID"]]
details = det[["CASE", "BUKRS", "LIFNR", "NAME1", "BELNR", "BLART", "BLDAT", "CPUDT", "USNAM", "XBLNR", "REF",
               "WRBTR", "WAERS", "AUGBL", "PAYMENT_TYPE", "REPRF"]].rename(columns={"REF": "XBLNR_CLEANED"})
print(f"Output  {len(summary)} cases with {len(details)} invoices; excess paid "
      + ", ".join(f"{c} {x:,.2f}" for c, x in summary.groupby("CURRENCY").EXCESS_PAID.sum().items()))

from openpyxl.styles import PatternFill, Font
OUT = "reference_duplicates.xlsx"
with pd.ExcelWriter(OUT, engine="openpyxl") as xl:
    summary.to_excel(xl, sheet_name="Summary", index=False)
    details.to_excel(xl, sheet_name="Details", index=False)
    shade = PatternFill("solid", start_color="F3E6DF")
    for name, df in (("Summary", summary), ("Details", details)):
        ws = xl.sheets[name]
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for cell in ws[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", start_color="C4613A")
        for i, col in enumerate(df.columns, 1):
            width = max(len(str(col)), *(len(str(x)) for x in df[col])) + 2
            ws.column_dimensions[ws.cell(1, i).column_letter].width = min(width, 45)
        for row, case in enumerate(df.CASE, 2):
            if case % 2 == 0:
                for cell in ws[row]:
                    cell.fill = shade
print("Saved", OUT)
