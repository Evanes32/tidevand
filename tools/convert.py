"""Convert DMI tide table TXT files (high/low water) into JSON for the app.

Usage:  python3 tools/convert.py raw/*/*.t.txt
Station names and regions come from raw/stations_dmi.json (DMI's own list),
matched on the file name, e.g. raw/2027/Mando.t.txt -> slug "Mando".
Writes data/<station>.json (all years merged) and data/stations.json (index).
Times in the files are Danish standard time (UTC+1); they are stored as UTC
epoch minutes, so the app shows summer time correctly on its own.
"""
import sys, json, re, unicodedata, datetime as dt
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data"

def slug(name):
    s = unicodedata.normalize("NFKD", name.replace("ø", "o").replace("Ø", "O").replace("æ", "ae").replace("å", "aa"))
    return re.sub(r"[^a-z0-9]+", "-", s.encode("ascii", "ignore").decode().lower()).strip("-")

def parse(path):
    head, ext = {}, []
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("#"):
            m = re.match(r"#\s*([^:]+):\s*(.*)", line)
            if m: head[m.group(1).strip()] = m.group(2).strip()
        elif line.strip():
            stamp, cm = line.split()
            t = dt.datetime.strptime(stamp, "%Y%m%d%H%M").replace(tzinfo=dt.timezone(dt.timedelta(hours=1)))
            ext.append([int(t.timestamp() // 60), round(float(cm), 1)])
    if "high and low" not in head.get("Parameter", ""):
        raise SystemExit(f"{path}: not a high/low TXT file (use the TXT link, not 10min)")
    num = lambda k: float(re.match(r"-?[\d.]+", head[k]).group()) if k in head else None
    lat_ref = "Lowest Astronomical Tide" in head.get("Reference", "")
    return {
        "id": slug(head["Station"]), "name": head["Station"], "number": head.get("Stat. number"),
        "lat": float(head["Latitude"].split("=")[1]), "lon": float(head["Longitude"].split("=")[1]),
        "datum": "LAT" if lat_ref else "MSL",
        # where mean sea level sits in the file's own height scale
        "msl": -num("LAT") if lat_ref and num("LAT") is not None else 0.0,
        "levels": {k: num(k) for k in ["LAT", "MLWS", "MLW", "MHW", "MHWS", "HAT"] if num(k) is not None},
        "ext": ext,
    }

REGIONS = {"Jylland, vestkysten": "Jutland west coast", "Limfjorden, vest": "Limfjord",
           "Jylland, østkysten": "Jutland east coast", "Fyn": "Funen", "Sjælland": "Zealand and islands",
           "Bornholm": "Bornholm"}

def main(paths):
    OUT.mkdir(exist_ok=True)
    names_file = Path(__file__).resolve().parent.parent / "raw" / "stations_dmi.json"
    names = {x["slug"]: x for x in json.loads(names_file.read_text(encoding="utf-8"))} if names_file.exists() else {}
    stations = {}
    for p in paths:
        s = parse(p)
        meta = names.get(Path(p).name.split(".")[0])
        if meta:
            s["name"], s["region"] = meta["name"], REGIONS.get(meta["region"], meta["region"])
            s["id"] = slug(meta["slug"])
        if s["id"] in stations:
            stations[s["id"]]["ext"] += s["ext"]
        else:
            stations[s["id"]] = s
    index = []
    for s in stations.values():
        s["ext"] = sorted({e[0]: e for e in s["ext"]}.values())
        (OUT / f"{s['id']}.json").write_text(json.dumps(s, ensure_ascii=False, separators=(",", ":")))
        first = dt.datetime.fromtimestamp(s["ext"][0][0] * 60, dt.timezone.utc).date()
        last = dt.datetime.fromtimestamp(s["ext"][-1][0] * 60, dt.timezone.utc).date()
        L = s["levels"]
        index.append({k: s.get(k) for k in ["id", "name", "region", "lat", "lon", "datum"]}
                     | {"range": round(L["MHW"] - L["MLW"]), "from": str(first), "to": str(last)})
        print(f"{s['name']:28} {len(s['ext']):5} tides  {first} to {last}  range {L['MHW']-L['MLW']:.0f} cm")
    old = {x["id"]: x for x in json.loads((OUT / "stations.json").read_text())} if (OUT / "stations.json").exists() else {}
    old.update({x["id"]: x for x in index})
    (OUT / "stations.json").write_text(json.dumps(sorted(old.values(), key=lambda x: -x["lat"]), ensure_ascii=False, separators=(",", ":")))

if __name__ == "__main__":
    main(sys.argv[1:])
