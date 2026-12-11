# Check box of the Lab notebook. The notebook loads this file only when the box runs,
# so an AI assistant in the notebook never sees the checks or the expected numbers.
import os, re, tempfile, datetime, urllib.request
import pandas as pd
def give_brand_look(path):
    from openpyxl import load_workbook
    from openpyxl.styles import Font, PatternFill
    wb = load_workbook(path)
    head, peach = PatternFill("solid", start_color="C4613A"), PatternFill("solid", start_color="F3E6DF")
    for ws in wb.worksheets:
        if ws.max_row < 1:
            continue
        names = [str(cell.value or "").lower() for cell in ws[1]]
        case_col = next((i + 1 for i, n in enumerate(names) if "case" in n), None)
        for cell in ws[1]:
            cell.font, cell.fill = Font(bold=True, color="FFFFFF"), head
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        shade, last = False, object()
        for r in range(2, ws.max_row + 1):
            if case_col:
                value = ws.cell(r, case_col).value
                if value != last:
                    shade, last = not shade, value
            else:
                shade = r % 2 == 1
            for cell in ws[r]:
                cell.fill = peach if shade else PatternFill()
        for col in ws.columns:
            width = max(len(str(cell.value or "")) for cell in col) + 2
            ws.column_dimensions[col[0].column_letter].width = min(width, 45)
    wb.save(path)
# The answer key is fetched only now and deleted right after reading, so an AI assistant can never find it in this session.
KEYFILE = os.path.join(tempfile.gettempdir(), "answer_key.csv")
urllib.request.urlretrieve("https://raw.githubusercontent.com/auditdatalab/lakeside_practice_data/main/ANSWER_KEY/answer_key.csv", KEYFILE)
key = pd.read_csv(KEYFILE, dtype=str, keep_default_na=False)
os.remove(KEYFILE)
# The expected numbers are fetched only now, so the AI never sees them while it writes the script.
from IPython.display import HTML, display
rows = [r.strip().strip("|").split("|") for r in urllib.request.urlopen("https://raw.githubusercontent.com/auditdatalab/lakeside_practice_data/main/labs/01_duplicate_invoices/prompt.md").read().decode("utf-8").split("***")[2].splitlines() if r.startswith("|") and not r.startswith("|---")]
display(HTML("<b>The numbers you should get</b><table>" + "".join(
    "<tr>" + "".join(f"<{'th' if i == 0 else 'td'} style='text-align:left;padding:3px 12px'>{c.strip()}</{'th' if i == 0 else 'td'}>" for c in r) + "</tr>"
    for i, r in enumerate(rows)) + "</table>"))
real = key[(key.TEST == "A01_DUPLICATE_INVOICE") & (key.VERDICT == "REAL") & key.ROLE.isin(["ORIGINAL", "DUPLICATE"])]
planted = dict(zip(real.BELNR, real.DETAIL))
IN = "lakeside_practice_data/INPUTS/"
bkpf = pd.read_csv(IN + "BKPF.csv", dtype=str, keep_default_na=False, usecols=["BUKRS", "BELNR", "BLART", "BLDAT", "STBLG"])
bseg = pd.read_csv(IN + "BSEG.csv", dtype=str, keep_default_na=False, usecols=["BUKRS", "BELNR", "KOART", "SHKZG", "LIFNR", "WRBTR"])
inv = bseg[bseg.KOART == "K"].merge(bkpf[bkpf.BLART.isin(["KR", "RE"])], on=["BUKRS", "BELNR"])
if not os.path.exists("duplicates.xlsx"):
    print("There is no duplicates.xlsx in this notebook yet, even if the AI says it saved one.")
    print("Tell the AI: \"The script did not save duplicates.xlsx. Add the code that saves it, as the prompt asks, and run it again.\" Then run this box again.")
else:
    made = datetime.datetime.fromtimestamp(os.path.getmtime("duplicates.xlsx")).strftime("%H:%M")
    sheets = pd.read_excel("duplicates.xlsx", sheet_name=None, dtype=str)
    # Evidence sheets (the recurring charges that were cleared, the reconciliation) list invoices that are explained, not reported.
    reported = {n: df for n, df in sheets.items() if not any(w in n.lower() for w in ("recurr", "reconcil"))} or sheets
    text = " ".join(str(v) for df in reported.values() for v in df.values.ravel())
    found = {n.zfill(10) for n in re.findall(r"(?<!\d)\d{8,10}(?!\d)", text)} & set(inv.BELNR)
    hit, extra = found & set(planted), found - set(planted)
    missing = set(planted) - found
    print(f"Checking duplicates.xlsx, saved at {made} (Colab time). It lists {len(found)} invoices.")
    print(f"  Real duplicates found: {len(hit)} of {len(planted)}")
    print(f"  Look alikes (not duplicates): {len(extra)}")
    hints = []
    if extra:
        x = inv[inv.BELNR.isin(extra)]
        if ((x.STBLG != "") | (x.SHKZG == "S")).any():
            hints.append("Some look alikes are reversals or credit notes: remind the AI of rule 2.")
        x = inv.assign(M=inv.BLDAT.str[:7])
        months = x.groupby(["LIFNR", "WRBTR"]).M.transform("nunique")
        if x[months >= 3].BELNR.isin(extra).any():
            hints.append("Some look alikes are monthly rent or contract charges: remind the AI of rule 6.")
    reasons = [planted[b] for b in missing]
    if any("typed differently" in r for r in reasons):
        hints.append("Duplicates with a reference typed differently are missing: remind the AI of rule 3.")
    if any("two vendor accounts" in r for r in reasons):
        hints.append("Duplicates under a second vendor account are missing: remind the AI of rule 4.")
    if any("Recurring charge" in r for r in reasons):
        hints.append("A month in which a contract was charged twice is missing: remind the AI of rule 6.")
    if missing and not hints:
        hints.append("Some duplicates are missing: compare amounts, currencies and invoice dates with rule 5.")
    if not missing and not extra:
        print("\nWell done: every real duplicate is in the file, and nothing else.")
    for h in hints:
        print("  Hint:", h)
    try:
        give_brand_look("duplicates.xlsx")
        print("\nduplicates.xlsx now has a coloured header, filters and every other case shaded. To download it: click the folder icon on the left, then the three dots next to duplicates.xlsx, then Download.")
    except Exception:
        print("\nTo download duplicates.xlsx: click the folder icon on the left, then the three dots next to the file, then Download.")
