"""
Writes the RAW_SE16N variant: the same data as INPUTS, formatted the way an
SE16N "unconverted list" download often arrives. Used in the preflight lesson.
Quirks: title lines, pipe separators, dotted separator lines, German style
dates (DD.MM.YYYY) and amounts (1.234,56), key fields shown without leading
zeros, padded columns, and a trailing summary line.
Usage: python make_raw.py DATASET_FOLDER
"""
import sys, os, csv, re

AMOUNT_COLS = {"WRBTR", "DMBTR", "NETPR", "NETWR"}
ALPHA_COLS = {"LIFNR", "BELNR", "AUGBL", "STBLG", "EBELN", "ANLN1", "PERNR", "CHANGENR", "OBJECTID"}
DATE_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")

def conv(col, v):
    if v == "":
        return v
    if col in AMOUNT_COLS:
        whole, dec = v.split(".")
        neg = whole.startswith("-")
        whole = whole.lstrip("-")
        g = ""
        while len(whole) > 3:
            g = "." + whole[-3:] + g
            whole = whole[:-3]
        return whole + g + "," + dec + ("-" if neg else "")
    m = DATE_RE.match(v)
    if m:
        return f"{m.group(3)}.{m.group(2)}.{m.group(1)}"
    if col in ALPHA_COLS and v.isdigit():
        return v.lstrip("0") or "0"
    return v

def main(base):
    src, dst = os.path.join(base, "INPUTS"), os.path.join(base, "RAW_SE16N")
    os.makedirs(dst, exist_ok=True)
    for fn in sorted(os.listdir(src)):
        if not fn.endswith(".csv") or fn == "CLOSE_CALENDAR.csv":
            continue
        table = fn[:-4]
        with open(os.path.join(src, fn), encoding="utf-8") as f:
            rows = list(csv.reader(f))
        head, data = rows[0], [[conv(c, v) for c, v in zip(rows[0], r)] for r in rows[1:]]
        width = [max(len(head[i]), *(len(r[i]) for r in data)) if data else len(head[i]) for i in range(len(head))]
        line = "-" * (sum(width) + 3 * len(width) + 1)
        fmt = lambda r: "| " + " | ".join(x.ljust(w) for x, w in zip(r, width)) + " |"
        with open(os.path.join(dst, table + ".txt"), "w", encoding="utf-8", newline="\r\n") as f:
            f.write(f"Table:          {table}\n")
            f.write(f"Displayed Fields: {len(head)} of {len(head)}  Fixed Columns: 0  List Width 1023\n\n")
            f.write(line + "\n" + fmt(head) + "\n" + line + "\n")
            for r in data:
                f.write(fmt(r) + "\n")
            f.write(line + "\n\n")
            f.write(f"{len(data)} Entries found\n")

if __name__ == "__main__":
    main(sys.argv[1])
