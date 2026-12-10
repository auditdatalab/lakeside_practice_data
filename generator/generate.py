"""
Audit Data Lab practice dataset generator.

Builds the fictional "Lakeside Components Group" SAP style extract for fiscal
year 2025, with planted audit findings and a separate answer key.

Everything here is invented. Table and field names follow SAP's public
documentation. No real company, person or employer data is used.

Usage:  python generate.py OUTPUT_FOLDER
The random seed is fixed, so every run produces identical files.
"""
import sys, os, csv, random, datetime as dt
from collections import defaultdict

SEED = 20250101
R = random.Random(SEED)
D = dt.date
ONE = dt.timedelta(days=1)
YEAR_START, YEAR_END = D(2025, 1, 1), D(2025, 12, 31)
EXTRACT_DATE = D(2026, 1, 31)          # the day the "auditor" ran SE16N

# ---------------------------------------------------------------- calendar
def workdays(y, m):
    d0 = D(y, m, 1)
    out = []
    while d0.month == m:
        if d0.weekday() < 5:
            out.append(d0)
        d0 += ONE
    return out

def close_date(period):
    """Period close calendar (auxiliary file, not an SAP table)."""
    if period <= 11:
        return workdays(2025, period + 1)[4]
    if period == 12:
        return workdays(2026, 1)[14]
    return D(2026, 2, 6)                # special period 13, year end adjustments

CLOSE = {p: close_date(p) for p in range(1, 14)}

def rand_day(start, end):
    return start + dt.timedelta(days=R.randint(0, (end - start).days))

def rand_workday(start, end):
    for _ in range(100):
        x = rand_day(start, end)
        if x.weekday() < 5:
            return x
    return start

def next_workday(x):
    while x.weekday() >= 5:
        x += ONE
    return x

def tm(h0, h1):
    """Random clock time between hour h0 and h1 (h1 exclusive)."""
    s = R.randint(h0 * 3600, h1 * 3600 - 1)
    return f"{s//3600:02d}:{s%3600//60:02d}:{s%60:02d}"

def office_time():
    return tm(7, 19)

def cents(x):
    return int(round(x * 100))

def lognormal_amount(median, sigma, lo, hi):
    while True:
        v = R.lognormvariate(0, sigma) * median
        if lo <= v <= hi:
            return cents(v)

# ---------------------------------------------------------------- company codes
T001 = [
    dict(BUKRS="1000", BUTXT="Lakeside Components GmbH", ORT01="Hamburg", LAND1="DE", WAERS="EUR", KTOPL="LCCA"),
    dict(BUKRS="2000", BUTXT="Lakeside Components Polska Sp. z o.o.", ORT01="Poznan", LAND1="PL", WAERS="PLN", KTOPL="LCCA"),
    dict(BUKRS="3000", BUTXT="Lakeside Components UK Ltd", ORT01="Leeds", LAND1="GB", WAERS="GBP", KTOPL="LCCA"),
]
CUR = {"1000": "EUR", "2000": "PLN", "3000": "GBP"}
FX = {"1000": 1.0, "2000": 4.3, "3000": 0.85}           # amount scale only
COUNTRY = {"1000": "DE", "2000": "PL", "3000": "GB"}
TAX = {"1000": ("V1", 0.19), "2000": ("V3", 0.23), "3000": ("V5", 0.20)}
SHARE = {"1000": 0.60, "2000": 0.25, "3000": 0.15}

# ---------------------------------------------------------------- users
USERS = {
    "1000": dict(md=["SBERGER", "AKLEIN"], ap=["LSCHMIDT", "PHOFMANN", "KWAGNER"],
                 gl=["FMUELLER", "CSCHULZ"], buy=["BFISCHER", "JWEBER", "MKOCH"], tr=["NBECKER"], wh=["WLANGE", "RSTEIN"]),
    "2000": dict(md=["MWOJCIK"], ap=["TNOWAK", "AKOWALSKA"],
                 gl=["KZIELINSKI"], buy=["PLEWANDOWSKI", "EDUDEK"], tr=["MSZYMANSKA"], wh=["GMAJEWSKI"]),
    "3000": dict(md=["JHARRIS"], ap=["RPATEL", "EJONES"],
                 gl=["DTAYLOR"], buy=["SCLARKE"], tr=["OWRIGHT"], wh=["TBROOKS"]),
}
OLD_MD = ["HBRAUN", "UVOGEL", "GKRAWCZYK", "LMORGAN"]   # former master data staff
BATCH = "BATCH_FI"
IF_TRAVEL = "IF_TRAVEL"

# ---------------------------------------------------------------- GL accounts
GL = [
    ("011000", "Buildings", "X"), ("021000", "Machinery and equipment", "X"),
    ("031000", "Vehicles", "X"), ("032000", "IT hardware", "X"),
    ("011900", "Accumulated depreciation buildings", "X"),
    ("021900", "Accumulated depreciation machinery", "X"),
    ("031900", "Accumulated depreciation vehicles", "X"),
    ("032900", "Accumulated depreciation IT hardware", "X"),
    ("113100", "Bank main account", "X"), ("113109", "Bank outgoing payments clearing", "X"),
    ("154000", "Input VAT", "X"), ("159000", "Down payments made", "X"),
    ("160000", "Trade payables (vendor reconciliation)", "X"),
    ("191100", "Goods received / invoice received clearing", "X"),
    ("196000", "Accrued expenses", "X"), ("176000", "Payroll liabilities", "X"),
    ("300000", "Raw materials and parts inventory", "X"), ("276000", "Cash discount received", ""),
    ("400000", "Raw materials consumption", ""), ("410000", "Purchased services", ""),
    ("415000", "Freight and logistics", ""), ("420000", "Utilities", ""),
    ("430000", "Rent and leasing", ""), ("440000", "Consulting and legal fees", ""),
    ("450000", "IT and software", ""), ("460000", "Travel expenses", ""),
    ("470000", "Repairs and maintenance", ""), ("480000", "Other operating expenses", ""),
    ("481000", "Office supplies", ""), ("490000", "Depreciation", ""),
    ("500000", "Wages and salaries", ""),
]
KOSTL = {b: [f"{b[0]}{i:03d}{j}0" for i, j in [(1, 1), (1, 2), (2, 1), (2, 2), (3, 1), (4, 1), (5, 1), (5, 2), (6, 1), (7, 1)]] for b in CUR}

# ---------------------------------------------------------------- names
ROOTS = ["Alder", "Brenn", "Corvan", "Dellmar", "Elsing", "Farrow", "Grenz", "Halden", "Ivor", "Jasper",
         "Kessel", "Lorn", "Marbeck", "Norden", "Ostwald", "Pellar", "Quist", "Rothen", "Selberg", "Tarnow",
         "Ulden", "Varel", "Wendt", "Yarrow", "Zellin", "Ambros", "Birken", "Castor", "Dorrin", "Eskel",
         "Fennig", "Gorsk", "Hollis", "Ilmar", "Jorvik", "Kranz", "Lindqvist", "Morwen", "Nessel", "Orlik",
         "Pruss", "Ravel", "Sorby", "Tellan", "Uhlen", "Vossberg", "Wildan", "Zarek", "Aston", "Brisk"]
WORDS = {
    "DE": ["Hydraulik", "Metallbau", "Antriebstechnik", "Logistik", "Kunststofftechnik", "Elektro", "Werkzeugbau",
           "Industrieservice", "Verpackung", "Beratung", "Facility Service", "IT Systeme", "Stahlhandel", "Dichtungen"],
    "PL": ["Metal", "Technika", "Logistyka", "Elektro", "Serwis", "Opakowania", "Systemy", "Handel", "Narzedzia", "Konsulting"],
    "GB": ["Engineering", "Supplies", "Logistics", "Fasteners", "Electrical", "Services", "Packaging", "Consulting", "Castings", "Systems"],
}
LEGAL = {"DE": ["GmbH", "GmbH & Co. KG", "AG", "KG"], "PL": ["Sp. z o.o.", "S.A.", "Sp. j."], "GB": ["Ltd", "Limited", "plc"]}
CITIES = {"DE": [("Hamburg", "20"), ("Bremen", "28"), ("Hannover", "30"), ("Kiel", "24"), ("Dortmund", "44"), ("Leipzig", "04"),
                 ("Stuttgart", "70"), ("Nuernberg", "90")],
          "PL": [("Poznan", "60"), ("Wroclaw", "50"), ("Lodz", "90"), ("Gdansk", "80"), ("Katowice", "40")],
          "GB": [("Leeds", "LS"), ("Sheffield", "S"), ("Manchester", "M"), ("Bradford", "BD"), ("York", "YO")]}
STREETS = {"DE": ["Hafenstrasse", "Industrieweg", "Am Kanal", "Gewerbering", "Lindenallee", "Muehlenweg"],
           "PL": ["ul. Przemyslowa", "ul. Lipowa", "ul. Fabryczna", "ul. Polna", "ul. Kolejowa"],
           "GB": ["Mill Lane", "Canal Street", "Station Road", "Park Way", "Foundry Road"]}
FIRST = {"DE": ["Anna", "Jonas", "Lea", "Felix", "Marie", "Paul", "Sophie", "Lukas", "Hannah", "Tim", "Clara", "Moritz"],
         "PL": ["Anna", "Piotr", "Kasia", "Tomasz", "Magda", "Pawel", "Ewa", "Marek", "Zofia", "Jakub"],
         "GB": ["Emily", "James", "Olivia", "Harry", "Grace", "Jack", "Amelia", "George", "Chloe", "Noah"]}
LAST = {"DE": ["Brandt", "Lorenz", "Seidel", "Engel", "Kuehn", "Pohl", "Graf", "Busch", "Franke", "Arnold", "Voigt", "Sauer"],
        "PL": ["Nowicki", "Wrobel", "Kaczmarek", "Mazur", "Krawiec", "Pawlak", "Michalski", "Sikora", "Baran", "Rutkowski"],
        "GB": ["Walker", "Hughes", "Wood", "Turner", "Hill", "Cooper", "Ward", "Morris", "Kelly", "Bennett"]}

used_names = set()
def company_name(cc):
    for _ in range(1000):
        n = f"{R.choice(ROOTS)} {R.choice(WORDS[cc])} {R.choice(LEGAL[cc])}"
        if n not in used_names:
            used_names.add(n)
            return n
    raise RuntimeError

# ---------------------------------------------------------------- banks
BANK_CODES = {"DE": [f"{R.randint(10, 89)}0{R.randint(10, 99)}{R.randint(100, 999)}" for _ in range(10)],
              "PL": [f"{R.randint(10, 99)}{R.randint(100000, 999999)}" for _ in range(8)],
              "GB": [f"{R.randint(10, 99)}{R.randint(1000, 9999)}" for _ in range(8)]}
GB_BANK = ["LCBK", "NRTH", "WSTB", "MDLD"]
used_iban = set()

def iban_of(cc, bban):
    s = bban + cc + "00"
    num = "".join(str(int(ch, 36)) for ch in s)
    return f"{cc}{98 - int(num) % 97:02d}{bban}"

def new_bank(cc):
    while True:
        bankl = R.choice(BANK_CODES[cc])
        if cc == "DE":
            bankn = f"{R.randint(10**9, 10**10 - 1)}"; bban = bankl + bankn
        elif cc == "PL":
            bankn = "".join(str(R.randint(0, 9)) for _ in range(16)); bban = bankl + bankn
        else:
            bankn = f"{R.randint(10**7, 10**8 - 1)}"; bban = R.choice(GB_BANK) + bankl + bankn
        ib = iban_of(cc, bban)
        if ib not in used_iban:
            used_iban.add(ib)
            return dict(BANKS=cc, BANKL=bankl, BANKN=bankn, IBAN=ib)

def register_iban(b, valid_from):
    k = (b["BANKS"], b["BANKL"], b["BANKN"])
    if k not in TIBAN or valid_from < TIBAN[k]["VALID_FROM"]:
        TIBAN[k] = dict(BANKS=b["BANKS"], BANKL=b["BANKL"], BANKN=b["BANKN"], BKONT="", IBAN=b["IBAN"], VALID_FROM=valid_from)

def bank_at(lifnr, day):
    cur = bank_hist[lifnr][0][1]
    for frm, b in bank_hist[lifnr]:
        if frm <= day:
            cur = b
    return cur

def tax_number(cc):
    if cc == "DE":
        return f"DE{R.randint(10**8, 10**9 - 1)}"
    if cc == "PL":
        return f"{R.randint(10**9, 10**10 - 1)}"
    return f"GB{R.randint(10**8, 10**9 - 1)}"

# ================================================================ master data
vendors = {}     # LIFNR -> dict
LFB1 = []        # rows
LFBK = []
TIBAN = {}        # (BANKS, BANKL, BANKN) -> dict(IBAN, VALID_FROM)
bank_hist = {}    # LIFNR -> [(valid from, bank dict)]
next_lifnr = [100000]

CAT_GL = {"material": "400000", "logistics": "415000", "service": "410000", "utility": "420000",
          "rent": "430000", "consulting": "440000", "it": "450000", "maint": "470000", "office": "481000",
          "other": "480000", "employee": "460000"}
CAT_COUNT = [("material", 250), ("logistics", 55), ("service", 110), ("utility", 14), ("rent", 14),
             ("consulting", 30), ("it", 32), ("maint", 40), ("office", 20), ("other", 25)]

def add_vendor(home, cat, name=None, erdat=None, ernam=None, ktokk=None, stcd1=None, bank=None,
               extra_bukrs=(), zterm=None):
    lifnr = f"{next_lifnr[0]:010d}"
    next_lifnr[0] += R.randint(1, 3)
    cc = COUNTRY[home]
    if erdat is None:
        erdat = rand_workday(D(2011, 1, 1), D(2024, 11, 30))
    if ernam is None:
        ernam = R.choice(OLD_MD) if erdat.year < 2021 else R.choice(USERS[home]["md"])
    city, plz = R.choice(CITIES[cc])
    v = dict(LIFNR=lifnr, NAME1=name or company_name(cc),
             STRAS=f"{R.choice(STREETS[cc])} {R.randint(1, 180)}",
             PSTLZ=(f"{plz}{R.randint(100, 999)}" if cc == "DE" else f"{plz}{R.randint(100, 999)}" if cc == "PL" else f"{plz}{R.randint(1, 28)} {R.randint(1, 9)}{R.choice('ABDEFGHJ')}{R.choice('LNPQRSTU')}"),
             ORT01=city, LAND1=cc, STCD1=stcd1 if stcd1 is not None else tax_number(cc),
             KTOKK=ktokk or "ZDOM", ERDAT=erdat, ERNAM=ernam, SPERR="", LOEVM="",
             cat=cat, home=home, weight=R.paretovariate(1.3))
    if cc == "PL" and v["PSTLZ"]:
        v["PSTLZ"] = f"{plz}{R.randint(100, 999)}"[:2] + "" + f"{R.randint(100, 999)}"
        v["PSTLZ"] = v["PSTLZ"][:2] + "" + v["PSTLZ"][2:]
    vendors[lifnr] = v
    b = bank or new_bank(cc)
    register_iban(b, erdat)
    LFBK.append(dict(LIFNR=lifnr, BANKS=b["BANKS"], BANKL=b["BANKL"], BANKN=b["BANKN"], BKONT="", BVTYP="",
                     KOINH=v["NAME1"][:60]))
    bank_hist[lifnr] = [(erdat, dict(b))]
    for bk in (home,) + tuple(extra_bukrs):
        LFB1.append(dict(LIFNR=lifnr, BUKRS=bk, AKONT="160000",
                         ZTERM=zterm or R.choice(["Z030", "Z030", "Z030", "Z214", "Z214", "Z014", "Z060", "Z045"]),
                         ZWELS="T" if cc == COUNTRY[bk] else "U",
                         REPRF="X", ERDAT=max(erdat, erdat), ERNAM=ernam, SPERR=""))
    return lifnr

def pick_home():
    x = R.random()
    return "1000" if x < 0.60 else "2000" if x < 0.85 else "3000"

for cat, n in CAT_COUNT:
    for _ in range(n):
        h = pick_home()
        extra = []
        if cat in ("material", "logistics", "it") and R.random() < 0.18:
            extra = [b for b in CUR if b != h][:R.randint(1, 2)]
        add_vendor(h, cat, extra_bukrs=extra)

# a few blocked and deleted vendors (no postings)
for _ in range(12):
    l = add_vendor(pick_home(), "other")
    vendors[l]["SPERR"] = "X"; vendors[l]["inactive"] = True
    for r in LFB1:
        if r["LIFNR"] == l:
            r["SPERR"] = "X"
for _ in range(6):
    l = add_vendor(pick_home(), "other")
    vendors[l]["LOEVM"] = "X"; vendors[l]["SPERR"] = "X"; vendors[l]["inactive"] = True

# ---------------------------------------------------------------- employees
PA0001, PA0002, PA0009 = [], [], []
employees = []
for i in range(400):
    bk = "1000" if i < 240 else "2000" if i < 340 else "3000"
    cc = COUNTRY[bk]
    pernr = f"{10001 + i:08d}"
    vor, nach = R.choice(FIRST[cc]), R.choice(LAST[cc])
    begda = rand_workday(D(2003, 1, 1), D(2024, 12, 31))
    b = new_bank(cc)
    e = dict(PERNR=pernr, VORNA=vor, NACHN=nach, BUKRS=bk, bank=b, BEGDA=begda)
    employees.append(e)
    PA0001.append(dict(PERNR=pernr, BEGDA=begda, ENDDA=D(9999, 12, 31), BUKRS=bk, KOSTL=R.choice(KOSTL[bk]), ENAME=f"{vor} {nach}"))
    PA0002.append(dict(PERNR=pernr, BEGDA=begda, ENDDA=D(9999, 12, 31), NACHN=nach, VORNA=vor))
    PA0009.append(dict(PERNR=pernr, SUBTY="0", BEGDA=begda, ENDDA=D(9999, 12, 31), BANKS=b["BANKS"], BANKL=b["BANKL"],
                       BANKN=b["BANKN"], IBAN=b["IBAN"], EMFTX=f"{vor} {nach}"))

# ================================================================ answer key
KEY = []   # dict(TEST, CASE, VERDICT, BUKRS, BELNR(placeholder id), LIFNR, PERNR, DETAIL)
def key(test, case, verdict, detail, doc=None, lifnr="", pernr="", bukrs="", role=""):
    KEY.append(dict(TEST=test, CASE=case, VERDICT=verdict, ROLE=role, doc=doc, BUKRS=bukrs, LIFNR=lifnr,
                    PERNR=pernr, DETAIL=detail))

# planted master data findings -------------------------------------------------
# A5: vendor shares bank account with an employee (4 real), employee vendors (6 legitimate)
emp_pool = [e for e in employees]
R.shuffle(emp_pool)
fraud_vendors = []
for k in range(4):
    e = emp_pool[k]
    bk = e["BUKRS"]
    l = add_vendor(bk, "consulting", erdat=rand_workday(D(2023, 3, 1), D(2025, 2, 28)), bank=dict(e["bank"]))
    fraud_vendors.append(l)
    key("A05_VENDOR_EMPLOYEE_BANK", f"A05_{k+1:02d}", "REAL", f"Vendor IBAN equals the IBAN of employee {e['PERNR']}",
        lifnr=l, pernr=e["PERNR"], bukrs=bk)
emp_vendors = []
for k in range(6):
    e = emp_pool[10 + k]
    bk = e["BUKRS"]
    l = add_vendor(bk, "employee", name=f"{e['VORNA']} {e['NACHN']}", ktokk="ZEMP", stcd1="", bank=dict(e["bank"]), zterm="Z014")
    emp_vendors.append(l)
    key("A05_VENDOR_EMPLOYEE_BANK", f"A05_N{k+1:02d}", "NOISE",
        f"Employee vendor (account group ZEMP) for travel expense refunds of employee {e['PERNR']}; same person, legitimate",
        lifnr=l, pernr=e["PERNR"], bukrs=bk)

# A09: segregation of duties, vendors created in 2025 by an AP clerk who then posts their invoices
sod_vendors = []
for k in range(3):
    l = add_vendor("2000", "service", erdat=rand_workday(D(2025, 2, 1), D(2025, 6, 30)), ernam="TNOWAK")
    sod_vendors.append(l)

# A08: dormant vendors reactivated with a bank change
dormant = []
for k in range(3):
    bk = ["1000", "1000", "3000"][k]
    l = add_vendor(bk, "other", erdat=rand_workday(D(2015, 1, 1), D(2018, 12, 31)), zterm="Z030")
    vendors[l]["dormant"] = True
    dormant.append(l)
seasonal = []
for k in range(3):
    l = add_vendor(pick_home(), "maint", erdat=rand_workday(D(2014, 1, 1), D(2019, 12, 31)))
    vendors[l]["seasonal"] = True
    seasonal.append(l)

# duplicate vendor accounts: pairs of accounts for one supplier
def twin(l, link):
    """Create a second account for the same supplier, linked by tax number or IBAN."""
    v = vendors[l]
    nm = v["NAME1"]
    nm2 = nm.replace(" GmbH & Co. KG", " GmbH").replace(" Ltd", " Limited") if R.random() < 0.5 else nm.upper()
    if nm2 == nm:
        nm2 = nm + " (new)"
    bank = None
    stcd = v["STCD1"] if link == "tax" else tax_number(v["LAND1"]) if False else ""
    if link == "iban":
        bank = dict(bank_hist[l][-1][1])
    l2 = add_vendor(v["home"], v["cat"], name=nm2, erdat=rand_workday(D(2025, 1, 15), D(2025, 4, 30)),
                    stcd1=stcd, bank=bank)
    vendors[l2]["twin_of"] = l
    return l2

# ================================================================ documents
docs = []           # every accounting document
def new_doc(**h):
    d0 = dict(id=len(docs), lines=[], STBLG_id=None, MONAT=None, BKTXT="", XBLNR="", tags=[])
    d0.update(h)
    docs.append(d0)
    return d0

def tax_split(bukrs, gross, mwskz=None):
    code, rate = TAX[bukrs]
    if mwskz == "V0":
        return "V0", gross, 0
    tax = int(round(gross * rate / (1 + rate)))
    return code, gross - tax, tax

def invoice(bukrs, lifnr, blart, bldat, gross, xblnr, usnam=None, cpudt=None, cputm=None, ebeln="", ebelp="",
            sgtxt="", credit=False, tcode=None, zlspr="", hkont=None, mwskz=None, pay="auto", zterm=None,
            item_lines=None, tax=None):
    """Vendor invoice or credit memo (KR, RE, KG)."""
    v = vendors[lifnr]
    if cpudt is None:
        cpudt = next_workday(bldat + dt.timedelta(days=R.choice([1, 2, 3, 4, 6, 8, 12])))
        if cpudt > YEAR_END:
            cpudt = YEAR_END
    budat = cpudt
    # a share of invoices entered in the first days of a month are posted to the previous period
    if cpudt.day <= 3 and cpudt.month > 1 and R.random() < 0.5 and bldat < cpudt.replace(day=1):
        budat = cpudt.replace(day=1) - ONE
    if usnam is None:
        usnam = R.choice(USERS[bukrs]["ap"])
    if tcode is None:
        tcode = "MIRO" if blart == "RE" else "FB65" if blart == "KG" else "FB60"
    lfb1 = [r for r in LFB1 if r["LIFNR"] == lifnr and r["BUKRS"] == bukrs]
    zt = zterm or (lfb1[0]["ZTERM"] if lfb1 else "Z030")
    d0 = new_doc(BUKRS=bukrs, BLART=blart, BLDAT=bldat, BUDAT=budat, CPUDT=cpudt, CPUTM=cputm or office_time(),
                 USNAM=usnam, TCODE=tcode, XBLNR=xblnr, kind="inv", credit=credit, pay=pay, LIFNR=lifnr,
                 gross=gross, ZTERM=zt, ZLSPR=zlspr, EBELN=ebeln)
    vs, gs = ("S", "H") if credit else ("H", "S")
    lfb = lfb1[0] if lfb1 else {}
    d0["lines"].append(dict(BSCHL="21" if credit else "31", KOART="K", SHKZG=vs, amt=gross, HKONT="160000",
                            LIFNR=lifnr, ZFBDT=bldat, ZTERM=zt, ZLSPR=zlspr, ZLSCH=lfb.get("ZWELS", "T"), SGTXT=sgtxt))
    if item_lines is not None:
        code = TAX[bukrs][0]
        for it, q, net in item_lines:
            if it["WEPOS"]:
                d0["lines"].append(dict(BSCHL="87" if credit else "86", KOART="S", SHKZG=gs, amt=net, MWSKZ=code, HKONT="191100",
                                        EBELN=it["EBELN"], EBELP=it["EBELP"], MENGE=q, SGTXT=it["TXZ01"]))
            else:
                d0["lines"].append(dict(BSCHL="50" if credit else "40", KOART="S", SHKZG=gs, amt=net, MWSKZ=code,
                                        HKONT=CAT_GL[it["cat"]], KOSTL=R.choice(KOSTL[bukrs]), EBELN=it["EBELN"],
                                        EBELP=it["EBELP"], MENGE=q, SGTXT=it["TXZ01"]))
        if tax:
            d0["lines"].append(dict(BSCHL="50" if credit else "40", KOART="S", SHKZG=gs, amt=tax, MWSKZ=code, HKONT="154000"))
        return d0
    code, net, tax = tax_split(bukrs, gross, mwskz or ("V0" if v["cat"] == "employee" else None))
    d0["lines"][0]["MWSKZ"] = code
    acct = hkont or CAT_GL[v["cat"]]
    d0["lines"].append(dict(BSCHL="50" if credit else "40", KOART="S", SHKZG=gs, amt=net, MWSKZ=code, HKONT=acct,
                            KOSTL=R.choice(KOSTL[bukrs]), SGTXT=sgtxt))
    if tax:
        d0["lines"].append(dict(BSCHL="50" if credit else "40", KOART="S", SHKZG=gs, amt=tax, MWSKZ=code, HKONT="154000"))
    return d0

def reverse(orig, cpudt, usnam=None):
    rv = new_doc(BUKRS=orig["BUKRS"], BLART=orig["BLART"], BLDAT=orig["BLDAT"], BUDAT=max(orig["BUDAT"], cpudt) if cpudt.month == orig["BUDAT"].month else cpudt,
                 CPUDT=cpudt, CPUTM=office_time(), USNAM=usnam or orig["USNAM"], TCODE="FB08", XBLNR=orig["XBLNR"],
                 kind="rev", LIFNR=orig.get("LIFNR", ""), pay="never", BKTXT="Reversal")
    for ln in orig["lines"]:
        n = dict(ln)
        n["SHKZG"] = "S" if ln["SHKZG"] == "H" else "H"
        n["BSCHL"] = {"31": "21", "21": "31", "40": "50", "50": "40"}[ln["BSCHL"]]
        rv["lines"].append(n)
    orig["STBLG_id"] = rv["id"]; rv["STBLG_id"] = orig["id"]
    orig["pay"] = "never"
    orig["clear_with"] = rv["id"]; rv["clear_with"] = rv["id"]
    return rv

# ---------------------------------------------------------------- reference formats
REF_FORMATS = ["INV{n}", "{n}", "RE{y}{n}", "F/{y}/{n}", "{n:08d}", "R{n}", "SI{n}", "FV/{n}/{y}", "{y}{n:05d}", "INV-{n}"]
ref_state = {}
def next_ref(lifnr):
    if lifnr not in ref_state:
        ref_state[lifnr] = [R.choice(REF_FORMATS), R.randint(1000, 90000)]
    f, n = ref_state[lifnr]
    ref_state[lifnr][1] += R.randint(1, 40)
    return f.format(n=n, y=25)

# ---------------------------------------------------------------- purchase orders
EKKO, EKPO = [], []
po_by_vendor = defaultdict(list)
next_ebeln = [4500000001]
MAT_TXT = {"material": ["Steel sheet 2mm", "Hydraulic seal set", "Bearing 6204", "Aluminium profile", "Cable harness",
                        "Casting housing", "Fastener kit M8", "Polymer granulate", "Copper wire", "Gear shaft"],
           "logistics": ["Freight Hamburg to Poznan", "Container transport", "Express parcel service", "Pallet storage"],
           "service": ["Machine cleaning", "Calibration service", "Temporary staff", "Waste disposal"],
           "it": ["Laptop", "Software licence", "Network switch", "Support hours"],
           "maint": ["Spare parts", "Repair service", "Inspection"]}
SERVICE_TXT = {"Freight Hamburg to Poznan", "Container transport", "Express parcel service", "Pallet storage",
               "Machine cleaning", "Calibration service", "Temporary staff", "Waste disposal", "Software licence",
               "Support hours", "Repair service", "Inspection"}
po_vendors = [l for l, v in vendors.items() if v["cat"] in ("material", "logistics", "it", "service", "maint")
              and not v.get("inactive") and not v.get("dormant") and l not in fraud_vendors and l not in sod_vendors]
weights = [vendors[l]["weight"] * (4 if vendors[l]["cat"] == "material" else 1) for l in po_vendors]

for _ in range(12000):
    l = R.choices(po_vendors, weights)[0]
    v = vendors[l]
    bks = [r["BUKRS"] for r in LFB1 if r["LIFNR"] == l]
    bk = R.choice(bks)
    if v.get("seasonal"):
        bedat = rand_workday(D(2025, 9, 15), D(2025, 11, 30))
    else:
        bedat = rand_workday(D(2024, 12, 1), D(2025, 12, 10))
    ebeln = f"{next_ebeln[0]}"; next_ebeln[0] += 1
    EKKO.append(dict(EBELN=ebeln, BUKRS=bk, BSART="NB", LIFNR=l, BEDAT=bedat, ERNAM=R.choice(USERS[bk]["buy"]), WAERS=CUR[bk]))
    items = []
    for p in range(R.choice([1, 1, 1, 2, 2, 3])):
        txt = R.choice(MAT_TXT.get(v["cat"], MAT_TXT["service"]))
        service = txt in SERVICE_TXT
        menge = R.choice([1, 2, 5, 10, 20, 25, 50, 100, 200, 500]) if not service else R.choice([1, 1, 2, 4, 8, 10, 20, 40])
        netwr = lognormal_amount(1500 * FX[bk], 1.25, 40 * FX[bk], 250000 * FX[bk])
        netpr = max(1, netwr // menge)
        it = dict(EBELN=ebeln, EBELP=f"{(p+1)*10:05d}", MATNR="" if service else f"{R.randint(100000, 999999)}",
                  TXZ01=txt, MENGE=menge, MEINS="AU" if service else "ST", NETPR=netpr, NETWR=netpr * menge,
                  WEPOS="" if service else "X", WEBRE="" if service else "X", KNTTP="K" if service else "",
                  cat=v["cat"])
        EKPO.append(it)
        items.append(it)
    po_by_vendor[l].append(dict(EBELN=ebeln, BUKRS=bk, BEDAT=bedat, items=items, LIFNR=l))

# ---------------------------------------------------------------- invoices against POs (RE / MIRO), item by item
code_rate = {b: TAX[b][1] for b in CUR}
po_invoices = []
uninvoiced = []      # (po, item, qty, expected GR date) received but not invoiced in 2025

def po_invoice(bk, l, po, qtys, bldat, ref, credit=False, cpudt=None, usnam=None, sgtxt=""):
    """MIRO invoice (or credit memo) for given quantities per PO item."""
    lines, net_total = [], 0
    for it, q in qtys:
        net = q * it["NETPR"]
        net_total += net
        lines.append((it, q, net))
    code, rate = TAX[bk]
    tax = int(round(net_total * rate))
    gross = net_total + tax
    d0 = invoice(bk, l, "RE", bldat, gross, ref, ebeln=po["EBELN"], credit=credit, cpudt=cpudt, usnam=usnam,
                 sgtxt=sgtxt, tcode="MIRO", item_lines=lines, tax=tax)
    d0["po"] = po
    d0["items"] = [(it, q, net) for it, q, net in lines]
    return d0

all_pos = [(l, p) for l, lst in po_by_vendor.items() for p in lst]
for l, po in all_pos:
    bk = po["BUKRS"]
    two = R.random() >= 0.86 and all(it["MENGE"] >= 5 for it in po["items"])
    shares = [0.6, 0.4] if two and R.random() < 0.5 else [0.5, 0.5] if two else [1.0]
    done = {it["EBELP"]: 0 for it in po["items"]}
    bldat = po["BEDAT"]
    for i, share in enumerate(shares):
        bldat = bldat + dt.timedelta(days=R.randint(3, 45))
        qtys = []
        for it in po["items"]:
            q = it["MENGE"] - done[it["EBELP"]] if i == len(shares) - 1 else max(1, round(it["MENGE"] * share))
            done[it["EBELP"]] += q
            qtys.append((it, q))
        if bldat < YEAR_START:
            continue
        if bldat > D(2025, 12, 29) or (vendors[l]["cat"] == "service" and R.random() < 0.3):
            for it, q in qtys:
                if it["WEPOS"]:
                    uninvoiced.append((po, it, q, bldat - dt.timedelta(days=R.randint(1, 6))))
            continue
        d0 = po_invoice(bk, l, po, qtys, bldat, next_ref(l))
        po_invoices.append(d0)

# ---------------------------------------------------------------- invoices without PO (KR / FB60)
nonpo_vendors = [l for l, v in vendors.items() if not v.get("inactive") and not v.get("dormant") and not v.get("seasonal")
                 and v["cat"] in ("service", "consulting", "it", "maint", "office", "other", "utility", "logistics")
                 and l not in fraud_vendors and l not in sod_vendors and "twin_of" not in v]
w2 = [vendors[l]["weight"] for l in nonpo_vendors]
SGTXT_KR = {"service": "Service charge", "consulting": "Consulting fees", "it": "Software subscription", "maint": "Repair work",
            "office": "Office supplies", "other": "Miscellaneous services", "utility": "Electricity and water", "logistics": "Freight charges"}
for _ in range(12300):
    l = R.choices(nonpo_vendors, w2)[0]
    v = vendors[l]
    bk = R.choice([r["BUKRS"] for r in LFB1 if r["LIFNR"] == l])
    bldat = rand_day(D(2024, 12, 20), D(2025, 12, 28))
    if bldat < YEAR_START:
        bldat = YEAR_START + dt.timedelta(days=R.randint(0, 5))
    gross = lognormal_amount(900 * FX[bk], 1.35, 15 * FX[bk], 90000 * FX[bk])
    xb = next_ref(l) if R.random() > 0.02 else ""
    invoice(bk, l, "KR", bldat, gross, xb, sgtxt=SGTXT_KR.get(v["cat"], ""))

# employee vendor travel refunds (no VAT)
for l in emp_vendors:
    bk = vendors[l]["home"]
    for _ in range(R.randint(6, 14)):
        bldat = rand_workday(YEAR_START, D(2025, 12, 15))
        invoice(bk, l, "KR", bldat, lognormal_amount(180 * FX[bk], 0.8, 20 * FX[bk], 2500 * FX[bk]),
                f"TR{R.randint(10000, 99999)}", mwskz="V0", sgtxt="Travel expense refund")

# seasonal vendors are paid normally via their PO invoices above (no bank change)
for l in seasonal:
    key("A08_DORMANT_VENDOR", f"A08_N{seasonal.index(l)+1:02d}", "NOISE",
        "Seasonal maintenance vendor: no postings until autumn, but no bank change and normal PO invoices", lifnr=l,
        bukrs=vendors[l]["home"])

# ================================================================ planted transaction findings
# ---------------------------------------------------------------- A03: invoices clustered under the approval limit
thr_vendor = add_vendor("1000", "consulting", erdat=D(2022, 5, 17), zterm="Z014")
for k in range(46):
    bldat = rand_workday(D(2025, 1, 10), D(2025, 12, 12))
    g = R.randint(480000, 499900)
    d0 = invoice("1000", thr_vendor, "KR", bldat, g, f"AC{2500 + k*3}", sgtxt="Advisory services")
    key("A03_APPROVAL_LIMIT", "A03_01", "REAL", "Invoice just under the EUR 5,000 approval limit for invoices without PO",
        doc=d0, lifnr=thr_vendor, bukrs="1000")

# ---------------------------------------------------------------- A05: invoices of the bank sharing vendors
for l in fraud_vendors:
    bk = vendors[l]["home"]
    for _ in range(R.randint(3, 6)):
        bldat = rand_workday(D(2025, 2, 1), D(2025, 11, 30))
        invoice(bk, l, "KR", bldat, lognormal_amount(3500 * FX[bk], 0.5, 800 * FX[bk], 14000 * FX[bk]),
                f"{R.randint(1, 99):02d}/{bldat.month:02d}/25", sgtxt="Consulting services")

# ---------------------------------------------------------------- A09: same user created vendor and posted invoice
for k in range(20):
    l = sod_vendors[k % 3]
    erd = vendors[l]["ERDAT"]
    bldat = rand_workday(erd + dt.timedelta(days=5), D(2025, 12, 5))
    d0 = invoice("2000", l, "KR", bldat, lognormal_amount(9000, 0.7, 1500, 60000), next_ref(l), usnam="TNOWAK",
                 sgtxt="Services")
    key("A09_SOD_CREATE_AND_POST", "A09_01", "REAL", "Invoice posted by the user who created the vendor (TNOWAK)",
        doc=d0, lifnr=l, bukrs="2000")

# ---------------------------------------------------------------- A07: invoice dated before the purchase order
cand = [d0 for d0 in po_invoices if d0["BLDAT"] >= D(2025, 2, 1) and d0["BLDAT"] <= D(2025, 11, 30)]
R.shuffle(cand)
ekko_by = {e["EBELN"]: e for e in EKKO}
moved = 0
for d0 in cand:
    if moved == 35:
        break
    e = ekko_by[d0["EBELN"]]
    # only POs that have one invoice
    if sum(1 for x in po_invoices if x["EBELN"] == d0["EBELN"]) != 1:
        continue
    gap = R.randint(1, 25)
    new_bedat = d0["BLDAT"] + dt.timedelta(days=gap)
    new_bedat = next_workday(new_bedat)
    # PO created after the invoice date but before the invoice was entered
    d0["CPUDT"] = next_workday(new_bedat + dt.timedelta(days=R.randint(0, 3)))
    if d0["CPUDT"] > YEAR_END:
        continue
    d0["BUDAT"] = d0["CPUDT"]
    e["BEDAT"] = new_bedat
    d0["tags"].append("A07")
    key("A07_INVOICE_BEFORE_PO", f"A07_{moved+1:02d}", "REAL",
        f"Invoice date {d0['BLDAT']} is {(new_bedat - d0['BLDAT']).days} days before PO {e['EBELN']} was created",
        doc=d0, lifnr=d0["LIFNR"], bukrs=d0["BUKRS"])
    moved += 1

# ---------------------------------------------------------------- A08: dormant vendor, bank change, large payment
CDHDR, CDPOS = [], []
chg = [1000]
def tabkey(lifnr, b):
    return f"100{lifnr}{b['BANKS']}{b['BANKL']:<15}{b['BANKN']:<18}"

def bank_change(lifnr, when, user, utime=None, to=None, holder=None):
    """Vendor bank change as XK02 logs it: the old LFBK record deleted, the new one inserted."""
    old = bank_hist[lifnr][-1][1]
    nb = to or new_bank(vendors[lifnr]["LAND1"])
    register_iban(nb, when)
    bank_hist[lifnr].append((when, dict(nb)))
    row = [x for x in LFBK if x["LIFNR"] == lifnr][0]
    row.update(BANKS=nb["BANKS"], BANKL=nb["BANKL"], BANKN=nb["BANKN"])
    if holder:
        row["KOINH"] = holder
    chg[0] += R.randint(1, 30)
    cn = f"{chg[0]:010d}"
    CDHDR.append(dict(OBJECTCLAS="KRED", OBJECTID=lifnr, CHANGENR=cn, USERNAME=user, UDATE=when, UTIME=utime or office_time(), TCODE="XK02"))
    CDPOS.append(dict(OBJECTCLAS="KRED", OBJECTID=lifnr, CHANGENR=cn, TABNAME="LFBK", TABKEY=tabkey(lifnr, nb), FNAME="KEY", CHNGIND="I",
                      VALUE_OLD="", VALUE_NEW=""))
    CDPOS.append(dict(OBJECTCLAS="KRED", OBJECTID=lifnr, CHANGENR=cn, TABNAME="LFBK", TABKEY=tabkey(lifnr, old), FNAME="KEY", CHNGIND="D",
                      VALUE_OLD="", VALUE_NEW=""))
    return nb

dormant_amounts = [3845000, 5212000, 4130000]
for k, l in enumerate(dormant):
    bk = vendors[l]["home"]
    when = rand_workday(D(2025, 9, 1), D(2025, 10, 24))
    bank_change(l, when, R.choice(USERS[bk]["md"]))
    bldat = when + dt.timedelta(days=R.randint(1, 4))
    amt = int(dormant_amounts[k] * FX[bk])
    d0 = invoice(bk, l, "KR", bldat, amt, f"{R.randint(2000, 9000)}", cpudt=next_workday(bldat + ONE),
                 sgtxt="Final settlement project", zterm="0001")
    d0["manual_pay"] = True
    key("A08_DORMANT_VENDOR", f"A08_{k+1:02d}", "REAL",
        f"No postings since before 2025, bank account changed on {when}, then a large invoice paid within days", doc=d0,
        lifnr=l, bukrs=bk)

# legitimate bank changes on active vendors
active_v = [l for l, v in vendors.items() if not v.get("inactive") and v["cat"] not in ("employee",) and l not in dormant
            and not v.get("seasonal")
            and l not in fraud_vendors and "twin_of" not in v]
perm_changed = R.sample(active_v, 25)
for l in perm_changed:
    bk = vendors[l]["home"]
    when = rand_workday(D(2025, 1, 10), D(2025, 12, 10))
    bank_change(l, when, R.choice(USERS[bk]["md"]))
    key("A06_TEMPORARY_BANK_CHANGE", f"A06_N{perm_changed.index(l)+1:02d}", "NOISE",
        f"Permanent bank change on {when}; later payments go to the new account, which is the current LFBK record",
        lifnr=l, bukrs=bk)

# ---------------------------------------------------------------- A01: duplicate invoices (the Lab 1 case)
dup_docs = []    # (case, role, doc)
def dup_pair(case, l1, l2, ref1, ref2, amount, mech, bk="1000", tcodes=("FB60", "FB60"), same_bldat=False,
             outcome="paid", d_first=None, third=None, src=None):
    bldat1 = d_first or rand_workday(D(2025, 2, 3), D(2025, 8, 29))
    gap = R.randint(12, 70)
    bldat2 = bldat1 if same_bldat else bldat1 + dt.timedelta(days=gap)
    v1 = vendors[l1]
    ebeln1 = ""
    blart1 = "KR"
    sg = SGTXT_KR.get(v1["cat"], "Supplier invoice")
    if src is not None:            # the original is an existing MIRO invoice against a purchase order
        a = src
        bldat1, amount, ref2 = a["BLDAT"], a["gross"], a["XBLNR"]
        bldat2 = bldat1 if same_bldat else bldat1 + dt.timedelta(days=gap)
    else:
        a = invoice(bk, l1, "KR", bldat1, amount, ref1, sgtxt=sg)
    b = invoice(bk, l2, "KR", bldat2, amount, ref2, sgtxt=sg)
    out = [a, b]
    if third:
        c = invoice(bk, l2, "KR", bldat2 + dt.timedelta(days=third), amount, ref2, sgtxt=sg)
        out.append(c)
    for i, x in enumerate(out):
        role = "ORIGINAL" if i == 0 else "DUPLICATE"
        key("A01_DUPLICATE_INVOICE", case, "REAL", mech, doc=x, lifnr=x["LIFNR"], bukrs=bk, role=role)
        x["tags"].append(case)
        dup_docs.append((case, role, x))
    last = out[-1]
    if outcome == "blocked":
        last["ZLSPR"] = "A"; last["lines"][0]["ZLSPR"] = "A"; last["pay"] = "never"
    elif outcome == "notdue":
        last["ZTERM"] = "Z060"; last["lines"][0]["ZTERM"] = "Z060"
    elif outcome == "creditnote":
        last["pay"] = "never"; last["cn_clear"] = True
    for x in out:
        x["dup_outcome"] = outcome
    return out

# vendor pools for duplicates, by duplicate check flag
v1000 = [l for l in nonpo_vendors if vendors[l]["home"] == "1000" and vendors[l]["cat"] in ("service", "maint", "it", "logistics", "other", "consulting")]
single_po = defaultdict(int)
for x in po_invoices:
    single_po[x["EBELN"]] += 1
def miro_sources(l):
    return [x for x in po_invoices if x["LIFNR"] == l and x["BUKRS"] == "1000" and not x["tags"] and single_po[x["EBELN"]] == 1
            and D(2025, 2, 3) <= x["BLDAT"] <= D(2025, 8, 29) and 200000 <= x["gross"] <= 1500000]
v1000_po = [l for l in po_by_vendor if vendors[l]["home"] == "1000" and vendors[l]["cat"] in ("logistics", "it", "maint", "service")
            and l in nonpo_vendors and miro_sources(l)]
R.shuffle(v1000); R.shuffle(v1000_po)
noflag = set()     # (lifnr, bukrs) that will get REPRF blank

def pick(pool):
    return pool.pop()

# the four MIRO plus FB60 cases reuse existing MIRO invoices as the original
miro_pick = []
for k in range(4):
    l = v1000_po.pop()
    if l in v1000: v1000.remove(l)
    src = R.choice(miro_sources(l))
    src["tags"].append("DUPSRC")
    miro_pick.append((l, src))
miro_iter = iter(miro_pick)
# amounts for the 24 paid pairs: 21 doubles plus one triple; overpaid = sum(doubles) + 2 * triple = 186,400.00
TARGET = 18640000 - sum(src["gross"] for l, src in miro_pick)
while True:
    amts = [R.randint(150000, 1400000) for _ in range(16)]
    trip = R.randint(400000, 900000)
    last_amt = TARGET - sum(amts) - 2 * trip
    if 150000 <= last_amt <= 1800000:
        amts.append(last_amt)
        break
amt_iter = iter(amts)

case_no = [0]
def cid():
    case_no[0] += 1
    return f"A01_{case_no[0]:02d}"

def variant_refs(k):
    n = R.randint(1000, 9999)
    return [(f"INV {n}", f"INV{n}"), (f"000{n}1", f"{n}1"), (f"RE25{n}O", f"RE25{n}0"),
            (f"F/2025/{n}", f"F-2025-{n}"), (f"inv{n}7", f"INV{n}7"), (f"SO 5{n}", f"S0 5{n}"),
            (f"2025 {n}", f"2025{n}")][k]

paid_cases = []
# 1) triple: rescanned reminder posted twice more, vendor without flag (3 pairs)
l = pick(v1000); noflag.add((l, "1000"))
paid_cases.append(dup_pair(cid(), l, l, f"INV{R.randint(10000, 99999)}", None, trip, "Rescanned supplier reminders posted as new invoices; the same invoice was paid three times", third=R.randint(15, 30)))
# fix ref of third/second to equal first
for x in paid_cases[-1][1:]:
    x["XBLNR"] = paid_cases[-1][0]["XBLNR"]
# 2) 12 exact doubles: 9 without flag, 3 with flag (those differ in invoice date or route)
for k in range(12):
    flagged = k >= 9
    src = None
    if k % 3 == 0:
        l, src = next(miro_iter)
        tc, mech = ("MIRO", "FB60"), "Posted twice through two routes: against the purchase order (MIRO) and as a direct invoice (FB60)"
        same = not flagged and R.random() < 0.5
    else:
        l = pick(v1000)
        if l in v1000_po: v1000_po.remove(l)
        tc, mech = ("FB60", "FB60"), ("Same invoice entered twice with identical data" if not flagged else
                                        "Supplier reminder posted as a new invoice with a new invoice date")
        same = not flagged
    if not flagged:
        noflag.add((l, "1000"))
    ref = next_ref(l)
    paid_cases.append(dup_pair(cid(), l, l, ref, ref, None if src else next(amt_iter), mech, tcodes=tc, same_bldat=same, src=src))
# 3) 5 reference variants: 4 without flag, 1 with flag
for k in range(5):
    l = pick(v1000)
    if l in v1000_po: v1000_po.remove(l)
    if k < 4:
        noflag.add((l, "1000"))
    r1, r2 = variant_refs(k)
    paid_cases.append(dup_pair(cid(), l, l, r1, r2, next(amt_iter), f"Reference typed differently: '{r1}' and '{r2}'"))
# 4) 4 duplicate vendor accounts: 3 involve a vendor without flag, 1 both flagged
for k in range(4):
    l = pick(v1000)
    if l in v1000_po: v1000_po.remove(l)
    l2 = twin(l, "tax" if k % 2 == 0 else "iban")
    if k < 3:
        noflag.add((l2, "1000"))
    ref = next_ref(l)
    r2 = "0" + ref if k == 1 else ref
    paid_cases.append(dup_pair(cid(), l, l2, ref, r2, next(amt_iter),
                               f"Same supplier under two vendor accounts {l} and {l2} (shared {'tax number' if k % 2 == 0 else 'bank account'})"))

# 5) seven duplicates NOT paid twice
unpaid_cases = []
for k, (kind, outcome) in enumerate([("exact", "creditnote"), ("exact", "creditnote"), ("exact", "creditnote"),
                                      ("variant", "blocked"), ("twin", "blocked"), ("variant", "notdue"), ("twin", "notdue")]):
    bk = ["2000", "3000", "1000", "2000", "1000", "3000", "1000"][k]
    pool = [x for x in nonpo_vendors if vendors[x]["home"] == bk and vendors[x]["cat"] in ("service", "maint", "it", "other")
            and not any(x == d[2]["LIFNR"] for d in dup_docs)]
    l = R.choice(pool)
    nonpo_vendors_set = None
    amt = lognormal_amount(4000 * FX[bk], 0.6, 600 * FX[bk], 30000 * FX[bk])
    first = rand_workday(D(2025, 3, 3), D(2025, 9, 30)) if outcome != "notdue" else rand_workday(D(2025, 10, 20), D(2025, 11, 7))
    if kind == "exact":
        ref = next_ref(l); r1, r2, l2 = ref, ref, l
        mech = "Same invoice entered twice; the duplicate was cleared against a supplier credit note, not paid"
    elif kind == "variant":
        r1, r2 = variant_refs(5 if outcome == "blocked" else 6); l2 = l
        mech = f"Reference typed differently: '{r1}' and '{r2}'"
    else:
        l2 = twin(l, "tax" if outcome == "blocked" else "iban")
        ref = next_ref(l); r1, r2 = ref, ref
        mech = f"Same supplier under two vendor accounts {l} and {l2}"
    if outcome == "blocked":
        mech += "; duplicate blocked for payment (payment block A)"
    if outcome == "notdue":
        mech += "; duplicate still open at extraction date, not yet due"
    out = dup_pair(cid(), l, l2, r1, r2, amt, mech, bk=bk, outcome=outcome, d_first=first)
    if outcome == "notdue":
        out[1]["BLDAT"] = out[0]["BLDAT"] + dt.timedelta(days=R.randint(20, 40))
        out[1]["CPUDT"] = next_workday(out[1]["BLDAT"] + dt.timedelta(days=2)); out[1]["BUDAT"] = out[1]["CPUDT"]
        for ln in out[1]["lines"]:
            if ln["KOART"] == "K":
                ln["ZFBDT"] = out[1]["BLDAT"]
        out[1]["ZTERM"] = "Z060"; out[1]["lines"][0]["ZTERM"] = "Z060"
        out[1]["pay_after"] = D(2026, 2, 20)
    unpaid_cases.append(out)

# three suppliers refunded a duplicate by credit note after payment (21 of 24 did not)
refund_cases = [paid_cases[2], paid_cases[6], paid_cases[14]]
for c in refund_cases:
    dup = c[-1]
    cn_date = rand_workday(dup["BLDAT"] + dt.timedelta(days=35), min(D(2025, 12, 10), dup["BLDAT"] + dt.timedelta(days=80)))
    cn = invoice("1000", dup["LIFNR"], "KG", cn_date, dup["gross"], f"CN{R.randint(10000, 99999)}", credit=True,
                 sgtxt=f"Credit for invoice {dup['XBLNR']} charged twice")
    key("A01_DUPLICATE_INVOICE", dup["tags"][-1], "REAL", "Supplier credit note refunding the duplicate payment", doc=cn,
        lifnr=dup["LIFNR"], bukrs="1000", role="SUPPLIER_CREDIT_NOTE")

# ---------------------------------------------------------------- A01 noise (false positives of the naive test)
noise_case = [0]
def ncase(prefix):
    noise_case[0] += 1
    return f"A01_N{noise_case[0]:03d}"

used_dup_vendors = {d[2]["LIFNR"] for d in dup_docs}
pool_noise = [l for l in nonpo_vendors if l not in used_dup_vendors]
R.shuffle(pool_noise)

# reversals: invoice, reversal, corrected posting (same reference and amount)
for k in range(20):
    l = pool_noise.pop()
    bk = R.choice([r["BUKRS"] for r in LFB1 if r["LIFNR"] == l])
    bl = rand_workday(D(2025, 1, 15), D(2025, 11, 20))
    g = lognormal_amount(1800 * FX[bk], 1.0, 100 * FX[bk], 40000 * FX[bk])
    ref = next_ref(l)
    o = invoice(bk, l, "KR", bl, g, ref, sgtxt="Posted to wrong cost center")
    rv = reverse(o, next_workday(o["CPUDT"] + dt.timedelta(days=R.randint(0, 6))))
    rp = invoice(bk, l, "KR", bl, g, ref, cpudt=rv["CPUDT"], usnam=o["USNAM"], sgtxt=SGTXT_KR.get(vendors[l]["cat"], ""))
    c = ncase("R")
    for role, x in (("REVERSED", o), ("REVERSAL", rv), ("CORRECT_POSTING", rp)):
        key("A01_DUPLICATE_INVOICE", c, "NOISE", "Reversed invoice, its reversal and the corrected posting", doc=x,
            lifnr=l, bukrs=bk, role=role)

# recurring charges at fixed amounts (rent, leasing, service contracts). As in real life, most quote the same contract
# number every month, some a generic word or nothing. Three of them have one month posted twice (A01_30 to A01_32).
rent_vendors = [l for l, v in vendors.items() if v["cat"] in ("rent",) and not v.get("inactive")]
GENERIC = [("RENT", 12), ("LEASE", 12), ("", 12), ("RENT", 12), ("SERVICE FEE", 4), ("MAINTENANCE", 4), ("CLEANING", 4),
           ("LEASE", 4), ("SERVICE FEE", 4)]
CONTRACT_REF = {0: "MV 2019/0412", 1: "LV 2023 0817", 3: "Contract 77120", 4: "SV 88231", 6: "UMOWA 4410077"}
SGTXT_RECUR = {0: "Monthly rent", 1: "Leasing instalment", 3: "Monthly rent", 4: "Service fee", 6: "Cleaning"}
# (series, month posted twice, case, paid twice?)
RECUR_DOUBLE = {1: (10, "A01_30", True), 4: (7, "A01_31", True), 3: (8, "A01_32", False)}
recur_extra = []
for k, (word, n) in enumerate(GENERIC):
    l = rent_vendors[k]
    bk = vendors[l]["home"]
    g = R.choice([1850, 2400, 3000, 4200, 5000, 6500, 9800, 12500]) * 100 * (4 if bk == "2000" else 1)
    if n == 4:
        g += R.randint(1, 99)
    c = ncase("G")
    months = range(1, 13) if n == 12 else (1, 4, 7, 10)
    ref = CONTRACT_REF.get(k, word)
    txt = SGTXT_RECUR.get(k) or ("Monthly rent" if "RENT" in word else "Leasing instalment" if "LEASE" in word or word == "" else word.title())
    for m in months:
        bl = D(2025, m, 1) if n == 12 else D(2025, m, R.randint(2, 6))
        x = invoice(bk, l, "KR", bl, g, ref, cpudt=next_workday(bl + dt.timedelta(days=R.randint(1, 5))), sgtxt=txt)
        dbl = RECUR_DOUBLE.get(k)
        if dbl and dbl[0] == m:
            mech = (f"Recurring charge with fixed reference '{ref}': the instalment for {bl:%B} was entered twice, once from the "
                    f"emailed PDF and once from the paper copy dated the day it arrived")
            key("A01_DUPLICATE_INVOICE", dbl[1], "REAL", mech, doc=x, lifnr=l, bukrs=bk, role="ORIGINAL")
            # the second posting draws from its own random stream, so the rest of the dataset stays unchanged
            R_main, R = R, random.Random(SEED + 30 + k)
            bl2 = bl + dt.timedelta(days=R.randint(5, 8))
            usr2 = R.choice([u for u in USERS[bk]["ap"] if u != x["USNAM"]])
            x2 = invoice(bk, l, "KR", bl2, g, ref, usnam=usr2, cpudt=next_workday(bl2 + ONE), sgtxt=txt)
            R = R_main
            x2["tags"].append("RECUR_DOUBLE")
            x2["pay"] = "never"
            if not dbl[2]:
                x2["ZLSPR"] = "A"; x2["lines"][0]["ZLSPR"] = "A"
            recur_extra.append((x, x2, dbl[2]))
            key("A01_DUPLICATE_INVOICE", dbl[1], "REAL", mech, doc=x2, lifnr=l, bukrs=bk, role="DUPLICATE")
        else:
            detail = (f"Recurring charge with fixed reference '{ref}' and fixed amount, one invoice per period" if ref != word else
                      f"Recurring charge with generic reference '{word}' and fixed amount, one invoice per period")
            key("A01_DUPLICATE_INVOICE", c, "NOISE", detail, doc=x, lifnr=l, bukrs=bk, role="RECURRING")
# rent with a proper invoice number each month (round amounts, no PO): noise for the round amount test
for k, l in enumerate(rent_vendors[9:14]):
    bk = vendors[l]["home"]
    g = R.choice([2000, 3000, 4000, 6000, 8000]) * 100 * (4 if bk == "2000" else 1)
    for m in range(1, 13):
        bl = D(2025, m, 1)
        x = invoice(bk, l, "KR", bl, g, next_ref(l), cpudt=next_workday(bl + ONE), sgtxt="Monthly rent per lease contract")

# down payments (KZ, special GL indicator A) and the final invoice with the same reference
DP = []
for k in range(15):
    l = pool_noise.pop()
    bk = R.choice([r["BUKRS"] for r in LFB1 if r["LIFNR"] == l])
    g = lognormal_amount(8000 * FX[bk], 0.7, 1500 * FX[bk], 80000 * FX[bk])
    ref = next_ref(l)
    dpd = rand_workday(D(2025, 1, 20), D(2025, 9, 30))
    dp = new_doc(BUKRS=bk, BLART="KZ", BLDAT=dpd, BUDAT=dpd, CPUDT=dpd, CPUTM=office_time(), USNAM=R.choice(USERS[bk]["tr"]),
                 TCODE="F-48", XBLNR=ref, kind="dp", LIFNR=l, pay="never", BKTXT="Down payment")
    dp["lines"].append(dict(BSCHL="29", KOART="K", SHKZG="S", amt=g, HKONT="159000", LIFNR=l, UMSKZ="A", ZFBDT=dpd, SGTXT="Down payment per proforma"))
    dp["lines"].append(dict(BSCHL="50", KOART="S", SHKZG="H", amt=g, HKONT="113109"))
    fin = invoice(bk, l, "KR", dpd + dt.timedelta(days=R.randint(20, 60)), g, ref, sgtxt="Final invoice, down payment deducted")
    fin["pay"] = "never"; fin["dp_clear"] = dp["id"]
    c = ncase("D")
    for role, x in (("DOWN_PAYMENT", dp), ("FINAL_INVOICE", fin)):
        key("A01_DUPLICATE_INVOICE", c, "NOISE", "Down payment and the final invoice with the same reference", doc=x,
            lifnr=l, bukrs=bk, role=role)

# credit memos that quote the invoice reference (full credit, goods returned): tuned later to hit the target
credit_noise = []
re_credit_pool = [x for x in po_invoices if not x["tags"] and single_po[x["EBELN"]] == 1
                  and all(it["WEPOS"] for it, q, n in x["items"]) and D(2025, 1, 10) <= x["BLDAT"] <= D(2025, 11, 15)
                  and x["LIFNR"] not in used_dup_vendors]
R.shuffle(re_credit_pool)
def add_credit_noise():
    blart = "RE" if len(credit_noise) % 2 else "KG"
    if blart == "RE":
        inv = re_credit_pool.pop()
        l, bk = inv["LIFNR"], inv["BUKRS"]
        cn = po_invoice(bk, l, inv["po"], [(it, q) for it, q, n in inv["items"]], inv["BLDAT"] + dt.timedelta(days=R.randint(5, 40)),
                        inv["XBLNR"], credit=True, sgtxt="Credit memo, goods returned")
        inv["tags"].append("CNSRC"); cn["tags"].append("CNSRC")
        inv["return_gr"] = cn["BLDAT"]
    else:
        l = pool_noise.pop()
        bk = R.choice([r["BUKRS"] for r in LFB1 if r["LIFNR"] == l])
        g = lognormal_amount(1200 * FX[bk], 1.0, 80 * FX[bk], 30000 * FX[bk])
        ref = next_ref(l)
        bl = rand_workday(D(2025, 1, 10), D(2025, 11, 15))
        inv = invoice(bk, l, "KR", bl, g, ref, sgtxt=SGTXT_KR.get(vendors[l]["cat"], ""))
        cn = invoice(bk, l, "KG", bl + dt.timedelta(days=R.randint(5, 40)), g, ref, credit=True,
                     tcode="FB65", sgtxt="Credit memo, service not rendered")
    c = ncase("C")
    for role, x in (("INVOICE", inv), ("CREDIT_MEMO", cn)):
        key("A01_DUPLICATE_INVOICE", c, "NOISE", "Invoice and full credit memo quoting the same reference", doc=x,
            lifnr=l, bukrs=bk, role=role)
    credit_noise.append((inv, cn))

N_CREDIT_NOISE = 80   # tuned so the naive exact match gives exactly 412 pairs
for _ in range(N_CREDIT_NOISE):
    add_credit_noise()

# ================================================================ journals (SA), batch postings, depreciation
GL_PAIRS = [("480000", "196000", "Accrual"), ("470000", "196000", "Accrual repairs"), ("410000", "196000", "Accrual services"),
            ("440000", "196000", "Accrual audit fees"), ("450000", "410000", "Reclass IT costs"), ("480000", "470000", "Reclass"),
            ("500000", "176000", "Payroll accrual"), ("420000", "196000", "Utilities accrual"), ("196000", "480000", "Accrual release")]

def journal(bk, budat, cpudt, cputm, usnam, n_lines=None, tcode="FB50", text=None, monat=None, amount=None):
    dbt, cdt, txt = R.choice(GL_PAIRS)
    amt = amount or lognormal_amount(2500 * FX[bk], 1.3, 50 * FX[bk], 300000 * FX[bk])
    d0 = new_doc(BUKRS=bk, BLART="SA", BLDAT=budat, BUDAT=budat, CPUDT=cpudt, CPUTM=cputm, USNAM=usnam, TCODE=tcode,
                 kind="je", pay="never", BKTXT=text or f"{txt} {budat.strftime('%m/%Y')}", MONAT=monat)
    n = n_lines or R.choice([2, 2, 2, 3, 4])
    parts = [amt] if n == 2 else [amt // (n - 1)] * (n - 2) + [amt - (amt // (n - 1)) * (n - 2)]
    for p in parts:
        d0["lines"].append(dict(BSCHL="40", KOART="S", SHKZG="S", amt=p, HKONT=dbt,
                                KOSTL=R.choice(KOSTL[bk]) if dbt[0] in "45" else "", SGTXT=txt))
    d0["lines"].append(dict(BSCHL="50", KOART="S", SHKZG="H", amt=amt, HKONT=cdt,
                            KOSTL=R.choice(KOSTL[bk]) if cdt[0] in "45" else "", SGTXT=txt))
    return d0

# normal manual journals by GL accountants
for _ in range(4200):
    bk = R.choices(list(CUR), [SHARE[b] for b in CUR])[0]
    m = R.randint(1, 12)
    wd = workdays(2025, m)
    if R.random() < 0.55:          # month end work: last 3 working days or first days of next month up to close
        budat = wd[-1]
        window_start = wd[-3]
        cpudt = rand_workday(window_start, CLOSE[m] - ONE)
    else:
        budat = R.choice(wd)
        cpudt = budat
    journal(bk, budat, cpudt, office_time(), R.choice(USERS[bk]["gl"]))

# recurring entries by batch job (night, first day of month)
for m in range(1, 13):
    for bk in CUR:
        day = D(2025, m, 1)
        for _ in range(8):
            d0 = journal(bk, day, day, tm(1, 3), BATCH, tcode="FBD5", text="Recurring allocation")
# travel expense interface: nightly, also weekends (noise for the night test)
d = YEAR_START
while d <= YEAR_END:
    if R.random() < 0.8:
        for _ in range(R.randint(1, 4)):
            d0 = journal("1000", d, d, tm(0, 4), IF_TRAVEL, tcode="PRRW", text="Travel expense posting run", n_lines=2,
                         amount=lognormal_amount(600, 0.8, 30, 9000))
            d0["lines"][0]["HKONT"] = "460000"; d0["lines"][1]["HKONT"] = "176000"; d0["lines"][1]["KOSTL"] = ""
    d += ONE
# A02 planted: journals entered after the period was closed (60)
for k in range(60):
    bk = R.choices(list(CUR), [SHARE[b] for b in CUR])[0]
    m = R.randint(1, 11) if k < 52 else 12
    budat = workdays(2025, m)[-1]
    lag = R.randint(1, 20)
    cpudt = next_workday(CLOSE[m] + dt.timedelta(days=lag))
    if cpudt.year == 2026 and m != 12:
        cpudt = D(2025, 12, 30)
    usr = R.choice(USERS[bk]["gl"])
    d0 = journal(bk, budat, cpudt, office_time(), usr, tcode="FB50",
                 amount=lognormal_amount(15000 * FX[bk], 1.0, 800 * FX[bk], 400000 * FX[bk]))
    key("A02_POST_CLOSE_JOURNALS", f"A02_{k+1:02d}", "REAL",
        f"Posting date {budat} (period {m}) entered on {cpudt}, after the period close on {CLOSE[m]}", doc=d0, bukrs=bk)
# legitimate year end adjustments in special period 13
for k in range(40):
    bk = R.choices(list(CUR), [SHARE[b] for b in CUR])[0]
    cpudt = rand_workday(D(2026, 1, 8), D(2026, 2, 5))
    d0 = journal(bk, D(2025, 12, 31), cpudt, office_time(), R.choice(USERS[bk]["gl"]), tcode="FB50", monat=13,
                 text="Year end adjustment")
    key("A02_POST_CLOSE_JOURNALS", f"A02_N{k+1:02d}", "NOISE",
        "Year end adjustment in special period 13, entered before the period 13 close; allowed", doc=d0, bukrs=bk)

# depreciation run (AF), monthly per company code
ANLA = []
CLASSES = [("1000", "Buildings", "011000", "011900"), ("2000", "Machinery", "021000", "021900"),
           ("3100", "Vehicles", "031000", "031900"), ("3200", "IT hardware", "032000", "032900")]
ASSET_TXT = {"1000": ["Production hall", "Warehouse", "Office building", "Workshop extension"],
             "2000": ["CNC machine", "Press line", "Injection moulding machine", "Welding robot", "Conveyor system", "Test bench"],
             "3100": ["Forklift", "Delivery van", "Company car", "Truck"], "3200": ["Server", "Laptop", "Network equipment", "Printer"]}
an = defaultdict(int)
for i in range(1500):
    bk = R.choices(list(CUR), [SHARE[b] for b in CUR])[0]
    cl = R.choices(CLASSES, [3, 40, 15, 42])[0]
    an[bk] += 1
    ANLA.append(dict(BUKRS=bk, ANLN1=f"{int(cl[0])*1000 + an[bk]:012d}", ANLN2="0000", ANLKL=f"{cl[0]:0>8}",
                     TXT50=R.choice(ASSET_TXT[cl[0]]), AKTIV=rand_workday(D(2008, 1, 1), D(2025, 11, 30)),
                     KOSTL=R.choice(KOSTL[bk])))
for m in range(1, 13):
    for bk in CUR:
        day = workdays(2025, m)[-1]
        d0 = new_doc(BUKRS=bk, BLART="AF", BLDAT=day, BUDAT=day, CPUDT=day, CPUTM=tm(20, 22), USNAM=BATCH, TCODE="AFAB",
                     kind="af", pay="never", BKTXT=f"Depreciation run {m:02d}/2025")
        for cl in CLASSES:
            a = lognormal_amount(20000 * FX[bk], 0.4, 2000 * FX[bk], 90000 * FX[bk])
            d0["lines"].append(dict(BSCHL="40", KOART="S", SHKZG="S", amt=a, HKONT="490000", KOSTL=R.choice(KOSTL[bk]), SGTXT=cl[1]))
            d0["lines"].append(dict(BSCHL="50", KOART="S", SHKZG="H", amt=a, HKONT=cl[3], SGTXT=cl[1]))

# ================================================================ goods receipts (MIGO) and A04
GRS = []          # goods receipt / return delivery records -> EKBE rows and WE documents

def goods_receipt(po, qtys, day, mvt="101"):
    bk = po["BUKRS"]
    g = dict(po=po, qtys=qtys, day=day, mvt=mvt, doc=None)
    if day >= YEAR_START:
        ret = mvt == "122"
        d0 = new_doc(BUKRS=bk, BLART="WE", BLDAT=day, BUDAT=day, CPUDT=day, CPUTM=office_time(), USNAM=R.choice(USERS[bk]["wh"]),
                     TCODE="MIGO", XBLNR=f"DN{R.randint(100000, 999999)}", kind="gr", pay="never",
                     BKTXT="Return delivery" if ret else "Goods receipt")
        for it, q in qtys:
            amt = q * it["NETPR"]
            inv_acct = "300000" if it["cat"] == "material" else CAT_GL[it["cat"]]
            d0["lines"].append(dict(BSCHL=("99" if ret else "89") if inv_acct == "300000" else ("91" if ret else "81"), KOART="S",
                                    SHKZG="H" if ret else "S", amt=amt, HKONT=inv_acct,
                                    KOSTL="" if inv_acct == "300000" else R.choice(KOSTL[bk]), EBELN=it["EBELN"], EBELP=it["EBELP"],
                                    MENGE=q, SGTXT=it["TXZ01"]))
            d0["lines"].append(dict(BSCHL="86" if ret else "96", KOART="S", SHKZG="S" if ret else "H", amt=amt, HKONT="191100",
                                    EBELN=it["EBELN"], EBELP=it["EBELP"], MENGE=q, SGTXT=it["TXZ01"]))
        g["doc"] = d0
    GRS.append(g)
    return g

# A04 planted: invoices paid although the goods were not (fully) received
a04_pool = [x for x in po_invoices if not x["tags"] and single_po[x["EBELN"]] == 1 and not x["credit"]
            and all(it["WEPOS"] for it, q, n in x["items"]) and D(2025, 2, 1) <= x["CPUDT"] <= D(2025, 11, 20)
            and x["LIFNR"] not in used_dup_vendors and vendors[x["LIFNR"]]["cat"] == "material"]
R.shuffle(a04_pool)
a04 = []
for x in a04_pool:
    if len(a04) == 25:
        break
    short = len(a04) >= 15
    if short and not any(q >= 4 for it, q, n in x["items"]):
        continue
    x["tags"].append("A04")
    x["gr_mode"] = "short" if short else "missing"
    a04.append(x)
    key("A04_GOODS_NOT_RECEIVED", f"A04_{len(a04):02d}", "REAL",
        "Invoice paid, but part of the invoiced quantity was never received" if short else
        "Invoice paid, but no goods receipt was ever posted for the purchase order", doc=x, lifnr=x["LIFNR"], bukrs=x["BUKRS"])

late_gr = 0
for x in po_invoices:
    po = x["po"]
    goods = [(it, q) for it, q, n in x["items"] if it["WEPOS"]]
    if x["credit"] or not goods:
        continue
    mode = x.get("gr_mode")
    if mode == "missing":
        continue
    if mode == "short":
        it0 = max(goods, key=lambda t: t[1])[0]
        goods = [(it, q - max(1, q // 4)) if it is it0 else (it, q) for it, q in goods]
    bedat = ekko_by[po["EBELN"]]["BEDAT"]
    lo = max(bedat, x["BLDAT"] - dt.timedelta(days=20))
    hi = max(lo, x["CPUDT"] - ONE)
    if not x["tags"] and x["CPUDT"] <= D(2025, 12, 10) and R.random() < 0.03:
        day = next_workday(x["CPUDT"] + dt.timedelta(days=R.randint(1, 6)))
        late_gr += 1
        key("A04_GOODS_NOT_RECEIVED", f"A04_N{late_gr:03d}", "NOISE",
            "Goods receipt posted a few days after the invoice, but before the payment", doc=x, lifnr=x["LIFNR"], bukrs=x["BUKRS"])
    else:
        day = rand_workday(lo, hi) if hi > lo else lo
    goods_receipt(po, goods, day)
    if x.get("return_gr"):
        goods_receipt(po, [(it, q) for it, q, n in x["items"]], x["return_gr"], mvt="122")
for po, it, q, day in uninvoiced:
    if day <= YEAR_END:
        goods_receipt(po, [(it, q)], max(day, ekko_by[po["EBELN"]]["BEDAT"]))
key("A04_GOODS_NOT_RECEIVED", "A04_N000", "NOISE",
    "Service items (EKPO WEPOS empty) never get a goods receipt by design; an invoice without receipt is normal for them")

# ================================================================ payments
def run_dates():
    out = []
    x = D(2025, 1, 2)
    while x <= D(2026, 3, 31):
        if x.weekday() in (1, 3):
            out.append(x)
        x += ONE
    return out
RUNS = run_dates()
ZDAYS = {"Z014": 14, "Z030": 30, "Z045": 45, "Z060": 60, "0001": 0, "Z214": 30}
DISC = {"Z214": (14, 0.02)}
HBKID = {"1000": "HB100", "2000": "HB200", "3000": "HB300"}

def due(d0):
    return d0["BLDAT"] + dt.timedelta(days=ZDAYS.get(d0["ZTERM"], 30))

# random open items: disputes (payment block R)
for d0 in docs:
    if d0["kind"] == "inv" and not d0["credit"] and d0["pay"] == "auto" and not d0["tags"] and R.random() < 0.025:
        d0["ZLSPR"] = "R"; d0["lines"][0]["ZLSPR"] = "R"; d0["pay"] = "never"

pay_groups = defaultdict(list)   # (bukrs, lifnr, run_date, manual) -> items
for d0 in docs:
    if d0["kind"] != "inv" or d0["pay"] != "auto" or d0["credit"]:
        continue
    if d0.get("manual_pay"):
        pdate = next_workday(d0["CPUDT"] + ONE)
        pay_groups[(d0["BUKRS"], d0["LIFNR"], pdate, True)].append(d0)
        continue
    rd = None
    if d0["ZTERM"] in DISC and not d0.get("pay_after"):
        last = d0["BLDAT"] + dt.timedelta(days=DISC[d0["ZTERM"]][0])
        ok = [r for r in RUNS if d0["CPUDT"] + ONE <= r <= last]
        if ok:
            rd = ok[-1]
            d0["disc"] = int(round(d0["gross"] * DISC[d0["ZTERM"]][1]))
    if rd is None:
        dd = max(due(d0) - dt.timedelta(days=3), d0["CPUDT"] + ONE)
        if d0.get("pay_after"):
            dd = d0["pay_after"]
        rd = next(r for r in RUNS if r >= dd)
    manual = R.random() < 0.03
    if manual:
        rd = next_workday(max(due(d0) - dt.timedelta(days=3), d0["CPUDT"] + ONE))
        d0["disc"] = 0
    pay_groups[(d0["BUKRS"], d0["LIFNR"], rd, manual)].append(d0)

# recurring charges posted twice: the second posting is paid in the same payment run as the first (or blocked)
for x, x2, paid in recur_extra:
    if paid:
        k = next(k for k, items in pay_groups.items() if any(i is x for i in items))
        x2["pay"] = "auto"
        pay_groups[k].append(x2)

# credit memos are offset in the vendor's next payment run after their date
credits = [d0 for d0 in docs if d0["kind"] == "inv" and d0["credit"] and not d0.get("cn_partner")]
by_vendor_runs = defaultdict(list)
for k in pay_groups:
    by_vendor_runs[(k[0], k[1])].append(k)
for cn in credits:
    ks = sorted([k for k in by_vendor_runs[(cn["BUKRS"], cn["LIFNR"])] if k[2] > cn["CPUDT"] and k[2] <= YEAR_END and not k[3]], key=lambda k: k[2])
    for k in ks:
        tot = sum(x["gross"] for x in pay_groups[k] if not x["credit"]) - sum(x["gross"] for x in pay_groups[k] if x["credit"])
        if tot > cn["gross"]:
            pay_groups[k].append(cn)
            break

# A06 planted: bank account switched just before a payment run and switched back right after it
a06_pool = [l for l in active_v if l not in perm_changed and vendors[l]["cat"] in ("service", "maint", "logistics", "material")
            and l not in used_dup_vendors and l not in sod_vendors and l != thr_vendor and l not in emp_vendors]
R.shuffle(a06_pool)
a06 = []
for l in a06_pool:
    if len(a06) == 3:
        break
    ks = sorted([k for k in by_vendor_runs[(vendors[l]["home"], l)] if not k[3]], key=lambda k: k[2])
    for k in ks:
        bk, _, rd, _ = k
        net = sum(-x["gross"] if x["credit"] else x["gross"] for x in pay_groups[k])
        if not (D(2025, 3, 1) <= rd <= D(2025, 11, 27)) or net < 800000 * FX[bk]:
            continue
        if any(abs((k2[2] - rd).days) <= 6 and k2 != k for k2 in by_vendor_runs[(bk, l)]):
            continue
        others = [k2[2] for (b2, l2), lst in by_vendor_runs.items() if l2 == l for k2 in lst if not k2[3] and k2 != k]
        if not any(x < rd - dt.timedelta(days=6) for x in others) or not any(rd + dt.timedelta(days=6) < x <= D(2025, 12, 31) for x in others):
            continue
        orig = dict(bank_hist[l][-1][1])
        usr = R.choice(USERS[bk]["md"])
        before = rd - dt.timedelta(days=1 if rd.weekday() == 3 else 4)
        after = rd + ONE
        fake = bank_change(l, before, usr, utime=tm(17, 19))
        bank_change(l, after, usr, utime=tm(7, 9), to=orig)
        a06.append((l, k))
        for x in pay_groups[k]:
            x["a06"] = len(a06)
        break

# duplicates cleared against a supplier credit note (clearing document AB, not a payment)
for d0 in [x for x in docs if x.get("cn_clear")]:
    cnd = rand_workday(d0["CPUDT"] + dt.timedelta(days=10), d0["CPUDT"] + dt.timedelta(days=30))
    cn = invoice(d0["BUKRS"], d0["LIFNR"], "KG", cnd, d0["gross"], f"CN{R.randint(10000, 99999)}", credit=True,
                 sgtxt=f"Credit note, invoice {d0['XBLNR']} received twice")
    cn["pay"] = "never"; cn["cn_partner"] = True
    clr = new_doc(BUKRS=d0["BUKRS"], BLART="AB", BLDAT=cn["CPUDT"], BUDAT=cn["CPUDT"], CPUDT=cn["CPUDT"],
                  CPUTM=office_time(), USNAM=d0["USNAM"], TCODE="F-44", kind="clr", pay="never", BKTXT="Clearing invoice with credit note")
    d0["clear_with"] = clr["id"]; cn["clear_with"] = clr["id"]
    key("A01_DUPLICATE_INVOICE", d0["tags"][-1], "REAL", "Clearing of the duplicate with a supplier credit note (cleared, but not paid)",
        doc=clr, lifnr=d0["LIFNR"], bukrs=d0["BUKRS"], role="CLEARING_NOT_PAYMENT")

# down payment clearing (F-54 simplified: one clearing document AB)
for fin in [x for x in docs if x.get("dp_clear") is not None]:
    dp = docs[fin["dp_clear"]]
    clr = new_doc(BUKRS=fin["BUKRS"], BLART="AB", BLDAT=fin["CPUDT"], BUDAT=fin["CPUDT"], CPUDT=fin["CPUDT"],
                  CPUTM=office_time(), USNAM=fin["USNAM"], TCODE="F-54", kind="clr", pay="never", BKTXT="Down payment clearing")
    fin["clear_with"] = clr["id"]; dp["clear_with"] = clr["id"]

# payment documents, payment run data (REGUH, REGUP)
payments_2026 = []
pay_docs = []
run_clock = {}
for k, items in sorted(pay_groups.items(), key=lambda kv: (kv[0][2], kv[0][0], kv[0][1])):
    bk, l, rd, manual = k
    gross = sum(-x["gross"] if x["credit"] else x["gross"] for x in items)
    disc = sum(x.get("disc", 0) for x in items if not x["credit"])
    if rd > EXTRACT_DATE or gross <= 0:
        continue
    if rd.year == 2026:
        payments_2026.append(dict(BUKRS=bk, date=rd, items=items))
        continue
    usr = R.choice(USERS[bk]["tr"])
    if manual:
        cputm = office_time()
    else:
        rk = (bk, rd)
        if rk not in run_clock:
            run_clock[rk] = R.randint(9 * 3600 + 900, 10 * 3600 + 2400)
        run_clock[rk] += R.randint(1, 4)
        c = run_clock[rk]
        cputm = f"{c//3600:02d}:{c%3600//60:02d}:{c%60:02d}"
    zlsch = [r for r in LFB1 if r["LIFNR"] == l and r["BUKRS"] == bk][0]["ZWELS"]
    p = new_doc(BUKRS=bk, BLART="KZ" if manual else "ZP", BLDAT=rd, BUDAT=rd, CPUDT=rd, CPUTM=cputm, USNAM=usr,
                TCODE="F-53" if manual else "F110", kind="pay", pay="never", LIFNR=l,
                BKTXT="Manual payment" if manual else f"Payment run {rd.strftime('%d.%m.%Y')}")
    p["lines"].append(dict(BSCHL="25", KOART="K", SHKZG="S", amt=gross, HKONT="160000", LIFNR=l, ZLSCH=zlsch, SGTXT="Payment"))
    if disc:
        p["lines"].append(dict(BSCHL="50", KOART="S", SHKZG="H", amt=disc, HKONT="276000", SGTXT="Cash discount"))
    p["lines"].append(dict(BSCHL="50", KOART="S", SHKZG="H", amt=gross - disc, HKONT="113109", HBKID=HBKID[bk]))
    p["clear_with"] = p["id"]
    p["run"] = None if manual else dict(LAUFD=rd, LAUFI=f"{bk[0]}{'TU' if rd.weekday() == 1 else 'TH'}1", bank=bank_at(l, rd),
                                        RZAWE=zlsch, RBETR=gross - disc, RSKON=disc, items=items)
    pay_docs.append(p)
    for x in items:
        x["clear_with"] = p["id"]
        x["pay_doc"] = p
for i, (l, k) in enumerate(a06):
    p = k_doc = pay_groups[k][0]["pay_doc"]
    key("A06_TEMPORARY_BANK_CHANGE", f"A06_{i+1:02d}", "REAL",
        f"Bank account changed the day before payment run {k[2]} and changed back the day after; the payment went to an account "
        f"that is no longer in LFBK", doc=p, lifnr=l, bukrs=k[0])
# ================================================================ periods, numbering
for d0 in docs:
    if d0["MONAT"] is None:
        d0["MONAT"] = d0["BUDAT"].month
    d0["GJAHR"] = 2025

RANGES = {"SA": 100000000, "AF": 200000000, "KR": 1900000000, "KG": 1700000000, "RE": 5100000000, "ZP": 2000000000,
          "KZ": 1500000000, "AB": 100000000 + 50000000, "WE": 4900000000}
counters = defaultdict(int)
for d0 in sorted(docs, key=lambda x: (x["CPUDT"], x["CPUTM"], x["id"])):
    k = (d0["BUKRS"], d0["BLART"])
    counters[k] += 1
    d0["BELNR"] = f"{RANGES[d0['BLART']] + counters[k]:010d}"
# material documents (MKPF/MSEG numbers), one number range for the whole client
mcount = 0
for g in sorted([g for g in GRS], key=lambda g: (g["day"], g["doc"]["CPUTM"] if g["doc"] else "", g["po"]["EBELN"])):
    mcount += 1
    g["MBLNR"] = f"{4999000000 + mcount:010d}" if g["day"].year == 2024 else f"{5000000000 + mcount:010d}"
    g["MJAHR"] = g["day"].year
    if g["doc"]:
        g["doc"]["AWKEY"] = f"{g['MBLNR']}{g['MJAHR']}"
for d0 in docs:
    if d0["kind"] == "inv" and d0.get("po") is not None:
        d0["AWKEY"] = f"{d0['BELNR']}2025"
c26 = defaultdict(int)
for p in sorted(payments_2026, key=lambda x: (x["date"], x["BUKRS"])):
    c26[p["BUKRS"]] += 1
    num = f"{RANGES['ZP'] + c26[p['BUKRS']]:010d}"
    for x in p["items"]:
        x["clear_2026"] = (num, p["date"])

for d0 in docs:
    if d0["STBLG_id"] is not None:
        d0["STBLG"] = docs[d0["STBLG_id"]]["BELNR"]; d0["STJAH"] = "2025"
    else:
        d0["STBLG"] = ""; d0["STJAH"] = ""
    aug = ("", "")
    if d0.get("clear_with") is not None:
        c = docs[d0["clear_with"]]
        aug = (c["BELNR"], c["BUDAT"])
    elif d0.get("clear_2026"):
        aug = d0["clear_2026"]
    d0["AUGBL"], d0["AUGDT"] = aug

# ================================================================ duplicate check flag (LFB1.REPRF)
active_lfb1 = [r for r in LFB1 if r["SPERR"] == "" and not vendors[r["LIFNR"]].get("inactive")]
target_blank = round(0.38 * len(active_lfb1))
must_flag = set()
for case, role, x in dup_docs:
    if (x["LIFNR"], x["BUKRS"]) not in noflag and x["BUKRS"] == "1000":
        must_flag.add((x["LIFNR"], x["BUKRS"]))
blank = set(noflag)
others = [(r["LIFNR"], r["BUKRS"]) for r in active_lfb1 if (r["LIFNR"], r["BUKRS"]) not in blank and (r["LIFNR"], r["BUKRS"]) not in must_flag]
# vendors created by former staff are the most likely to lack the flag
others.sort(key=lambda k: (vendors[k[0]]["ERDAT"].year >= 2021, R.random()))
for k in others:
    if len(blank) >= target_blank:
        break
    blank.add(k)
for r in LFB1:
    if (r["LIFNR"], r["BUKRS"]) in blank:
        r["REPRF"] = ""

# ================================================================ write files
os.makedirs(OUT := sys.argv[1], exist_ok=True)
IN = os.path.join(OUT, "INPUTS"); os.makedirs(IN, exist_ok=True)

def fmt(v):
    if isinstance(v, (dt.date,)):
        return v.isoformat()
    return v

def write(name, rows, cols):
    with open(os.path.join(IN, name + ".csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow([fmt(r.get(c, "")) for c in cols])

def money(c):
    return f"{c/100:.2f}"

write("T001", T001, ["BUKRS", "BUTXT", "ORT01", "LAND1", "WAERS", "KTOPL"])
write("SKA1", [dict(KTOPL="LCCA", SAKNR=a, XBILK=b) for a, t, b in GL], ["KTOPL", "SAKNR", "XBILK"])
write("SKAT", [dict(SPRAS="E", KTOPL="LCCA", SAKNR=a, TXT50=t) for a, t, b in GL], ["SPRAS", "KTOPL", "SAKNR", "TXT50"])
write("LFA1", sorted(vendors.values(), key=lambda v: v["LIFNR"]),
      ["LIFNR", "NAME1", "STRAS", "PSTLZ", "ORT01", "LAND1", "STCD1", "KTOKK", "ERDAT", "ERNAM", "SPERR", "LOEVM"])
write("LFB1", sorted(LFB1, key=lambda r: (r["LIFNR"], r["BUKRS"])), ["LIFNR", "BUKRS", "AKONT", "ZTERM", "ZWELS", "REPRF", "ERDAT", "ERNAM", "SPERR"])
write("LFBK", sorted(LFBK, key=lambda r: r["LIFNR"]), ["LIFNR", "BANKS", "BANKL", "BANKN", "BKONT", "BVTYP", "KOINH"])
write("TIBAN", sorted(TIBAN.values(), key=lambda r: (r["BANKS"], r["BANKL"], r["BANKN"])), ["BANKS", "BANKL", "BANKN", "BKONT", "IBAN", "VALID_FROM"])
write("EKKO", EKKO, ["EBELN", "BUKRS", "BSART", "LIFNR", "BEDAT", "ERNAM", "WAERS"])
write("EKPO", [dict(r, NETPR=money(r["NETPR"]), NETWR=money(r["NETWR"])) for r in EKPO],
      ["EBELN", "EBELP", "MATNR", "TXZ01", "MENGE", "MEINS", "NETPR", "NETWR", "KNTTP", "WEPOS", "WEBRE"])
# EKBE: purchase order history (goods receipts VGABE 1, invoice receipts VGABE 2)
ekbe = []
for g in GRS:
    for i, (it, q) in enumerate(g["qtys"], 1):
        ekbe.append(dict(EBELN=it["EBELN"], EBELP=it["EBELP"], VGABE="1", GJAHR=g["MJAHR"], BELNR=g["MBLNR"], BUZEI=f"{i:04d}",
                         BEWTP="E", BWART=g["mvt"], BUDAT=g["day"], MENGE=q, DMBTR=money(q * it["NETPR"]),
                         WAERS=CUR[g["po"]["BUKRS"]], SHKZG="H" if g["mvt"] == "122" else "S"))
for d0 in docs:
    if d0["kind"] == "inv" and d0.get("po") is not None:
        for i, (it, q, net) in enumerate(d0["items"], 1):
            ekbe.append(dict(EBELN=it["EBELN"], EBELP=it["EBELP"], VGABE="2", GJAHR=2025, BELNR=d0["BELNR"], BUZEI=f"{i:04d}",
                             BEWTP="Q", BWART="", BUDAT=d0["BUDAT"], MENGE=q, DMBTR=money(net), WAERS=CUR[d0["BUKRS"]],
                             SHKZG="H" if d0["credit"] else "S"))
ekbe.sort(key=lambda r: (r["EBELN"], r["EBELP"], r["BUDAT"], r["VGABE"], r["BELNR"]))
write("EKBE", ekbe, ["EBELN", "EBELP", "VGABE", "GJAHR", "BELNR", "BUZEI", "BEWTP", "BWART", "BUDAT", "MENGE", "DMBTR", "WAERS", "SHKZG"])
# REGUH / REGUP: payment run data (automatic payment program only)
reguh, regup = [], []
for p in sorted(pay_docs, key=lambda x: (x["BUKRS"], x["BELNR"])):
    run = p["run"]
    if run is None:
        continue
    b = run["bank"]
    reguh.append(dict(LAUFD=run["LAUFD"], LAUFI=run["LAUFI"], XVORL="", ZBUKR=p["BUKRS"], LIFNR=p["LIFNR"], VBLNR=p["BELNR"],
                      ZALDT=p["BUDAT"], RZAWE=run["RZAWE"], HBKID=HBKID[p["BUKRS"]], ZNME1=vendors[p["LIFNR"]]["NAME1"],
                      ZBNKS=b["BANKS"], ZBNKL=b["BANKL"], ZBNKN=b["BANKN"], ZIBAN=b["IBAN"], RBETR=money(run["RBETR"]),
                      RSKON=money(run["RSKON"]), WAERS=CUR[p["BUKRS"]]))
    for x in run["items"]:
        regup.append(dict(LAUFD=run["LAUFD"], LAUFI=run["LAUFI"], XVORL="", ZBUKR=p["BUKRS"], LIFNR=p["LIFNR"], VBLNR=p["BELNR"],
                          BUKRS=x["BUKRS"], BELNR=x["BELNR"], GJAHR=2025, BUZEI="001", BLART=x["BLART"], XBLNR=x["XBLNR"],
                          WRBTR=money(x["gross"]), SHKZG="S" if x["credit"] else "H", SKNTO=money(x.get("disc", 0) if not x["credit"] else 0)))
write("REGUH", reguh, ["LAUFD", "LAUFI", "XVORL", "ZBUKR", "LIFNR", "VBLNR", "ZALDT", "RZAWE", "HBKID", "ZNME1", "ZBNKS", "ZBNKL",
                       "ZBNKN", "ZIBAN", "RBETR", "RSKON", "WAERS"])
write("REGUP", regup, ["LAUFD", "LAUFI", "XVORL", "ZBUKR", "LIFNR", "VBLNR", "BUKRS", "BELNR", "GJAHR", "BUZEI", "BLART", "XBLNR",
                       "WRBTR", "SHKZG", "SKNTO"])
write("PA0001", PA0001, ["PERNR", "BEGDA", "ENDDA", "BUKRS", "KOSTL", "ENAME"])
write("PA0002", PA0002, ["PERNR", "BEGDA", "ENDDA", "NACHN", "VORNA"])
write("PA0009", PA0009, ["PERNR", "SUBTY", "BEGDA", "ENDDA", "BANKS", "BANKL", "BANKN", "IBAN", "EMFTX"])
write("ANLA", ANLA, ["BUKRS", "ANLN1", "ANLN2", "ANLKL", "TXT50", "AKTIV", "KOSTL"])
# change numbers follow the time of the change
renum = {}
for i, h in enumerate(sorted(CDHDR, key=lambda h: (h["UDATE"], h["UTIME"])), 1):
    renum[h["CHANGENR"]] = f"{4711000 + i * 37:010d}"
for h in CDHDR:
    h["CHANGENR"] = renum[h["CHANGENR"]]
for c in CDPOS:
    c["CHANGENR"] = renum[c["CHANGENR"]]
CDHDR.sort(key=lambda h: h["CHANGENR"]); CDPOS.sort(key=lambda c: (c["CHANGENR"], c["CHNGIND"] != "D"))
write("CDHDR", CDHDR, ["OBJECTCLAS", "OBJECTID", "CHANGENR", "USERNAME", "UDATE", "UTIME", "TCODE"])
write("CDPOS", CDPOS, ["OBJECTCLAS", "OBJECTID", "CHANGENR", "TABNAME", "TABKEY", "FNAME", "CHNGIND", "VALUE_OLD", "VALUE_NEW"])

docs_sorted = sorted(docs, key=lambda x: (x["BUKRS"], x["BELNR"]))
BKPF_COLS = ["BUKRS", "BELNR", "GJAHR", "BLART", "BLDAT", "BUDAT", "MONAT", "CPUDT", "CPUTM", "USNAM", "TCODE", "XBLNR",
             "BKTXT", "WAERS", "STBLG", "STJAH", "AWKEY"]
write("BKPF", [dict(d0, WAERS=CUR[d0["BUKRS"]]) for d0 in docs_sorted], BKPF_COLS)
BSEG_COLS = ["BUKRS", "BELNR", "GJAHR", "BUZEI", "BSCHL", "KOART", "SHKZG", "WRBTR", "DMBTR", "MWSKZ", "HKONT", "LIFNR",
             "UMSKZ", "ZFBDT", "ZTERM", "ZLSPR", "ZLSCH", "HBKID", "AUGDT", "AUGBL", "EBELN", "EBELP", "MENGE", "KOSTL", "SGTXT"]
bseg = []
for d0 in docs_sorted:
    for i, ln in enumerate(d0["lines"], 1):
        r = dict(BUKRS=d0["BUKRS"], BELNR=d0["BELNR"], GJAHR=2025, BUZEI=f"{i:03d}", BSCHL=ln["BSCHL"], KOART=ln["KOART"],
                 SHKZG=ln["SHKZG"], WRBTR=money(ln["amt"]), DMBTR=money(ln["amt"]), MWSKZ=ln.get("MWSKZ", ""),
                 HKONT=ln["HKONT"], LIFNR=ln.get("LIFNR", ""), UMSKZ=ln.get("UMSKZ", ""), ZFBDT=ln.get("ZFBDT", ""),
                 ZTERM=ln.get("ZTERM", ""), ZLSPR=ln.get("ZLSPR", ""), EBELN=ln.get("EBELN", ""), EBELP=ln.get("EBELP", ""),
                 KOSTL=ln.get("KOSTL", ""), SGTXT=ln.get("SGTXT", ""), ZLSCH=ln.get("ZLSCH", ""), HBKID=ln.get("HBKID", ""),
                 MENGE=ln.get("MENGE", ""))
        if ln["KOART"] == "K":
            r["AUGBL"], r["AUGDT"] = d0["AUGBL"], d0["AUGDT"]
        if ln["KOART"] == "K" and d0["kind"] == "inv":
            r["ZLSPR"] = d0["ZLSPR"]; r["ZTERM"] = d0["ZTERM"]
        bseg.append(r)
write("BSEG", bseg, BSEG_COLS)

# BSIK (open) and BSAK (cleared) vendor items, as an auditor would extract them on the extraction date
hdr = {(d0["BUKRS"], d0["BELNR"]): d0 for d0 in docs}
VCOLS = ["BUKRS", "LIFNR", "UMSKZ", "AUGDT", "AUGBL", "GJAHR", "BELNR", "BUZEI", "BUDAT", "BLDAT", "CPUDT", "WAERS", "XBLNR",
         "BLART", "MONAT", "BSCHL", "SHKZG", "DMBTR", "WRBTR", "MWSKZ", "SGTXT", "ZFBDT", "ZTERM", "ZLSPR", "EBELN"]
bsik, bsak = [], []
for r in bseg:
    if r["KOART"] != "K":
        continue
    h = hdr[(r["BUKRS"], r["BELNR"])]
    row = dict(r, BUDAT=h["BUDAT"], BLDAT=h["BLDAT"], CPUDT=h["CPUDT"], WAERS=CUR[h["BUKRS"]], XBLNR=h["XBLNR"],
               BLART=h["BLART"], MONAT=h["MONAT"])
    (bsak if r["AUGBL"] else bsik).append(row)
write("BSIK", bsik, VCOLS)
write("BSAK", bsak, VCOLS)

with open(os.path.join(IN, "CLOSE_CALENDAR.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["GJAHR", "MONAT", "CLOSE_DATE", "NOTE"])
    for p in range(1, 14):
        w.writerow([2025, p, CLOSE[p].isoformat(), "Special period, year end adjustments" if p == 13 else ""])

# ---------------------------------------------------------------- answer key
AK = os.path.join(OUT, "ANSWER_KEY"); os.makedirs(AK, exist_ok=True)
first_in_case = {}
for k in KEY:
    if k["ROLE"] in ("ORIGINAL", "DUPLICATE"):
        d0 = k["doc"]
        cur = first_in_case.get(k["CASE"])
        if cur is None or (d0["CPUDT"], d0["CPUTM"]) < (cur["CPUDT"], cur["CPUTM"]):
            first_in_case[k["CASE"]] = d0
for k in KEY:
    if k["ROLE"] in ("ORIGINAL", "DUPLICATE"):
        k["ROLE"] = "ORIGINAL" if k["doc"] is first_in_case[k["CASE"]] else "DUPLICATE"
with open(os.path.join(AK, "answer_key.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["TEST", "CASE", "VERDICT", "ROLE", "BUKRS", "BELNR", "GJAHR", "LIFNR", "PERNR", "XBLNR", "AMOUNT", "CURRENCY", "DETAIL"])
    for k in KEY:
        d0 = k["doc"]
        amt = ""
        if d0 is not None and d0["lines"]:
            amt = money(d0["lines"][0]["amt"])
        w.writerow([k["TEST"], k["CASE"], k["VERDICT"], k["ROLE"], k["BUKRS"] or (d0["BUKRS"] if d0 else ""),
                    d0["BELNR"] if d0 else "", 2025 if d0 else "", k["LIFNR"], k["PERNR"], d0["XBLNR"] if d0 else "",
                    amt, CUR.get(k["BUKRS"] or (d0["BUKRS"] if d0 else ""), ""), k["DETAIL"]])

print("documents", len(docs), "bseg lines", len(bseg))
print("vendor invoices KR/RE", sum(1 for d0 in docs if d0["BLART"] in ("KR", "RE") and d0["kind"] == "inv" and not d0["credit"]))
print("payments ZP/KZ in 2025", sum(1 for d0 in docs if d0["kind"] == "pay"), "goods receipts", len(GRS), "EKBE", len(ekbe), "REGUH", len(reguh))
print("vendors", len(vendors), "LFB1", len(LFB1), "active LFB1", len(active_lfb1), "REPRF blank", len(blank))

# ---------------------------------------------------------------- raw SE16N style variant
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_raw
make_raw.main(OUT)
