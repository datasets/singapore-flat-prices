"""Download HDB's resale flat transactions from data.gov.sg into a local cache.
    python3 scripts/fetch.py        (standard library only)

Five CSV files, one at a time with a pause between requests, because data.gov.sg limits request rates.
Each needs three steps: ask for the download, poll until it is ready, then fetch the file.
The files are 84 MB in all and list single flats by address, so they are not kept in this repo:
they go to raw/ (git-ignored) and archive/sources.json records URL, bytes, rows, sha256 and date.
The four older files are closed; scripts/build.py stops if their length changes.
"""
import datetime, hashlib, json, pathlib, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "raw"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets)"
API = "https://api-open.data.gov.sg/v1/public/api/datasets/{}/{}"
PAUSE = 12  # seconds between requests
# file name: dataset id, what data.gov.sg calls it, smallest size to accept
FILES = {
    "1990-1999.csv": ("d_ebc5ab87086db484f88045b47411ebc5", "Resale Flat Prices (Based on Approval Date), 1990 - 1999", 22_000_000),
    "2000-2012.csv": ("d_43f493c6c50d54243cc1eab0df142d6a", "Resale Flat Prices (Based on Approval Date), 2000 - Feb 2012", 29_000_000),
    "2012-2014.csv": ("d_2d5ff9ea31397b66239f245f57751537", "Resale Flat Prices (Based on Registration Date), From Mar 2012 to Dec 2014", 4_000_000),
    "2015-2016.csv": ("d_ea9ed51da2787afaf8e51f827c304208", "Resale Flat Prices (Based on Registration Date), From Jan 2015 to Dec 2016", 3_000_000),
    "2017-now.csv": ("d_8b84c4ee58e3cfc0ece0d773c8ca6abc", "Resale flat prices based on registration date from Jan-2017 onwards", 24_000_000),
}


def get(url, tries=5):
    for attempt in range(1, tries + 1):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - wait and retry (429 means too many requests), then fail loudly
            code = getattr(e, "code", None)
            if attempt == tries or code in (401, 403, 404):
                raise SystemExit(f"fetch: {url.split('?')[0]}: {e}")
            time.sleep(20 * attempt)


def download(dataset):
    get(API.format(dataset, "initiate-download"))
    for _ in range(15):
        time.sleep(PAUSE)
        data = json.loads(get(API.format(dataset, "poll-download"))).get("data") or {}
        if data.get("url"):
            time.sleep(2)
            return get(data["url"])
    raise SystemExit(f"fetch: {dataset}: the download never became ready")


RAW.mkdir(exist_ok=True)
files = []
for name, (dataset, title, smallest) in FILES.items():
    if files:
        time.sleep(PAUSE)
    body = download(dataset)
    if not body.lstrip(b"\xef\xbb\xbf").startswith(b"month,town,flat_type,") or len(body) < smallest:
        raise SystemExit(f"fetch: {name}: not the expected file ({len(body)} bytes, {body[:80]!r})")
    (RAW / name).write_bytes(body)
    files.append({"name": name, "title": title, "page": f"https://data.gov.sg/datasets/{dataset}/view",
                  "url": API.format(dataset, "initiate-download"), "bytes": len(body), "rows": len(body.splitlines()) - 1,
                  "sha256": hashlib.sha256(body).hexdigest()})
    print(f"{name}: {len(body)} bytes", flush=True)

(ROOT / "archive" / "sources.json").write_text(json.dumps(
    {"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "files": files}, indent=2) + "\n")
