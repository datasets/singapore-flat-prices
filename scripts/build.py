"""Build data/*.csv from the five HDB resale files that scripts/fetch.py puts in raw/.
    python3 scripts/build.py        (standard library only)

monthly.csv: one row per month and flat type. yearly.csv: one row per year, town and flat type.
by_year.csv: one row per year, all flats. by_town.csv: one row per town, last 12 full months.
Medians are of the prices as recorded, not adjusted for inflation or for the mix of flats sold.
A median on fewer than MIN_SALES sales is left blank; the count is always given. Rows that look
identical are kept: two like flats in one block can sell for the same price in a month.
The month of the download is still filling up, so it and its year are marked partial.
Stops if columns change, a month is missing or outside its file, a town or flat type is new, a price or
floor area is implausible, a closed file changes length, or the tables do not add up to the rows read.
"""
import collections, csv, json, pathlib, re, statistics

ROOT = pathlib.Path(__file__).resolve().parent.parent
MIN_SALES = 10
MILLION = 1_000_000
OLD = "month,town,flat_type,block,street_name,storey_range,floor_area_sqm,flat_model,lease_commence_date,resale_price".split(",")
NEW = OLD[:9] + ["remaining_lease", "resale_price"]
# file: columns, first month, last month (None: still growing), what the month means, rows in a closed file
FILES = {
    "1990-1999.csv": (OLD, "1990-01", "1999-12", "approval", 287196),
    "2000-2012.csv": (OLD, "2000-01", "2012-02", "approval", 369651),
    "2012-2014.csv": (OLD, "2012-03", "2014-12", "registration", 52203),
    "2015-2016.csv": (NEW, "2015-01", "2016-12", "registration", 37153),
    "2017-now.csv": (NEW, "2017-01", None, "registration", None),
}
TYPES = {"1 ROOM": "1-room", "2 ROOM": "2-room", "3 ROOM": "3-room", "4 ROOM": "4-room", "5 ROOM": "5-room",
         "EXECUTIVE": "Executive", "MULTI GENERATION": "Multi-generation"}
TOWNS = ["Ang Mo Kio", "Bedok", "Bishan", "Bukit Batok", "Bukit Merah", "Bukit Panjang", "Bukit Timah", "Central Area",
         "Choa Chu Kang", "Clementi", "Geylang", "Hougang", "Jurong East", "Jurong West", "Kallang/Whampoa",
         "Lim Chu Kang", "Marine Parade", "Pasir Ris", "Punggol", "Queenstown", "Sembawang", "Sengkang", "Serangoon",
         "Tampines", "Toa Payoh", "Woodlands", "Yishun"]
TOWN = {t.upper(): t for t in TOWNS}
ALL_TYPES, ALL_TOWNS = "All types", "All towns"
TYPE_ORDER, TOWN_ORDER = [ALL_TYPES, *TYPES.values()], [ALL_TOWNS, *TOWNS]


def stop(msg):
    raise SystemExit(f"build: {msg}")


def add(month, n):
    k = int(month[:4]) * 12 + int(month[5:]) - 1 + n
    return f"{k // 12}-{k % 12 + 1:02d}"


sources = json.loads((ROOT / "archive" / "sources.json").read_text())
today = sources["retrieved"][:7]  # the month of the download is incomplete
sales = []  # month, town, flat type, price, price per square metre
basis = {}
for name, (columns, first, last, kind, closed_rows) in FILES.items():
    count, months = 0, set()
    with open(ROOT / "raw" / name, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != columns:
            stop(f"{name}: columns changed: {reader.fieldnames}")
        for r in reader:
            count += 1
            month, town, kind_of_flat = r["month"], r["town"].strip(), r["flat_type"].strip().replace("MULTI-GEN", "MULTI GEN")
            if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month) or not first <= month <= (last or today):
                stop(f"{name}: month {month} does not belong here")
            if town not in TOWN or kind_of_flat not in TYPES:
                stop(f"{name}: unknown town or flat type: {town} / {kind_of_flat}")
            price, area = float(r["resale_price"]), float(r["floor_area_sqm"])
            if not 4000 <= price <= 5_000_000 or not 20 <= area <= 400:
                stop(f"{name}: implausible price or floor area: {r}")
            months.add(month)
            basis[month] = kind
            sales.append((month, TOWN[town], TYPES[kind_of_flat], price, price / area))
    if closed_rows and count != closed_rows:
        stop(f"{name}: a closed file now has {count} rows, not {closed_rows}; check what changed and update FILES")
    month = first
    while month <= (last or max(months)):
        if month not in months:
            stop(f"{name}: no sales for {month}")
        month = add(month, 1)

newest = max(basis)
if newest < add(today, -2):
    stop(f"the newest month is {newest}, but the file was downloaded in {today}")
full = newest if newest < today else add(newest, -1)  # last full month
partial_year = full[:4] if full[5:] != "12" else None
if newest[:4] != full[:4]:
    partial_year = newest[:4]


def group(key):
    out = collections.defaultdict(list)
    for s in sales:
        for k in key(s):
            out[k].append(s)
    return out


def num(x):
    return f"{x:.1f}".removesuffix(".0")


def stats(rows):
    """Sales, median price, median price per square metre, sales at S$1 million or more."""
    enough = len(rows) >= MIN_SALES
    return [len(rows), num(statistics.median(r[3] for r in rows)) if enough else "",
            num(round(statistics.median(r[4] for r in rows))) if enough else "", sum(r[3] >= MILLION for r in rows)]


def write(name, header, rows):
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"{name}: {len(rows)} rows")


def yes(b):
    return "yes" if b else "no"


STATS = ["sales", "median_price", "median_price_per_sqm", "sales_1m_or_more"]
monthly = group(lambda s: [(s[0], s[2]), (s[0], ALL_TYPES)])
yearly = group(lambda s: [(s[0][:4], a, b) for a in (s[1], ALL_TOWNS) for b in (s[2], ALL_TYPES)])
if sum(len(v) for (_, t), v in monthly.items() if t != ALL_TYPES) != len(sales):
    stop("monthly table does not add up to the sales read")
if sum(len(v) for (_, a, b), v in yearly.items() if a != ALL_TOWNS and b != ALL_TYPES) != len(sales):
    stop("yearly table does not add up to the sales read")

(ROOT / "data").mkdir(exist_ok=True)
write("monthly.csv", ["month", "flat_type", *STATS, "month_basis", "partial"],
      [[m, t, *stats(monthly[m, t]), basis[m], yes(m > full)]
       for m, t in sorted(monthly, key=lambda k: (k[0], TYPE_ORDER.index(k[1])))])
write("yearly.csv", ["year", "town", "flat_type", *STATS, "partial"],
      [[y, a, b, *stats(yearly[y, a, b]), yes(y == partial_year)]
       for y, a, b in sorted(yearly, key=lambda k: (k[0], TOWN_ORDER.index(k[1]), TYPE_ORDER.index(k[2])))])

rows = []
for y in sorted({k[0] for k in yearly}):
    n, median, per_sqm, million = stats(yearly[y, ALL_TOWNS, ALL_TYPES])
    kinds = {basis[m] for m in basis if m[:4] == y}
    rows.append([y, n, median, per_sqm, stats(yearly[y, ALL_TOWNS, "4-room"])[1], million, f"{100 * million / n:.2f}",
                 kinds.pop() if len(kinds) == 1 else "approval to February, registration from March", yes(y == partial_year)])
write("by_year.csv", ["year", "sales", "median_price", "median_price_per_sqm", "median_price_4_room",
                      "sales_1m_or_more", "share_1m_or_more", "month_basis", "partial"], rows)

start = add(full, -11)
recent = [s for s in sales if start <= s[0] <= full]
rows = []
for town in TOWN_ORDER:
    here = [s for s in recent if town in (ALL_TOWNS, s[1])]
    if here:
        by = {t: stats([s for s in here if s[2] == t])[:2] if any(s[2] == t for s in here) else [0, ""]
              for t in ("3-room", "4-room", "5-room")}
        rows.append([town, start, full, *stats(here), *(x for t in by for x in by[t])])
write("by_town.csv", ["town", "from_month", "to_month", *STATS,
                      *(f"{c}_{t}_room" for t in (3, 4, 5) for c in ("sales", "median_price"))], rows)
print(f"{len(sales)} sales, newest month {newest}, last full month {full}")
