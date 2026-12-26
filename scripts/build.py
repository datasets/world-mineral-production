"""Build world mine production, refinery production, capacity and reserves by country for about 90 mineral
commodities, 2024 and 2025, from the USGS Mineral Commodity Summaries 2026 data release (MCS2026_Commodities_Data.csv).

Keeps the "World ..." sections of each commodity chapter (the US salient statistics and import sources are left out;
datahub.io/core/us-mineral-statistics covers the US). The source is cp1252 text; values are strings with thousands
separators, and some are words or codes (W withheld, NA not available, — zero or none, Large, ranges, >x): those are
kept as text in value_text and leave value blank. One source row has its notes and critical-mineral cells swapped
(Yttrium world total); the build puts them back.

Also writes a derived table of the leading producer's share of world production for each commodity and measure in
2025, where USGS gives a numeric world total in the same unit.
Writes data/mineral-statistics.csv and data/leading-producers.csv. Standard library only.
Run: python3 scripts/build.py
"""
import collections
import csv
import io
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = ("https://www.sciencebase.gov/catalog/file/get/69837e43b66b01367d7ec7c7"
       "?f=__disk__d3%2Fac%2F84%2Fd3ac8466552946c5e8caa2c2c6338d9e1aff655d")
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
NUM = re.compile(r"^-?\d[\d,]*(\.\d+)?$")
ROUNDED = re.compile(r"[:,]?\s*\(?rounded\)?", re.I)  # world totals say "Mine production: rounded" or "...: Palladium, rounded"
FIELDS = ["commodity", "critical_mineral", "table", "country", "measure", "detail", "unit", "year", "value", "value_text", "notes"]


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": UA})
    text = urllib.request.urlopen(req, timeout=120).read().decode("cp1252")
    out = []
    for r in csv.DictReader(io.StringIO(text)):
        if not r["Section"].startswith("World"):
            continue
        critical, notes = r["Is critical mineral 2025"].strip(), r["Notes"].strip()
        if critical not in ("Yes", "No") and notes in ("Yes", "No"):
            critical, notes = notes, ""
        assert critical in ("Yes", "No"), r
        v = r["Value"].strip()
        num = v.replace(",", "") if NUM.match(v) else ""
        out.append({"commodity": r["Commodity"].strip(), "critical_mineral": "true" if critical == "Yes" else "false",
                    "table": r["Section"].strip(), "country": r["Country"].strip(), "measure": r["Statistics"].strip(),
                    "detail": r["Statistics_detail"].strip(), "unit": r["Unit"].strip(), "year": r["Year"].strip(),
                    "value": num, "value_text": "" if num else v, "notes": notes})
    keys = [tuple(o[k] for k in ("commodity", "table", "country", "measure", "detail", "unit", "year")) for o in out]
    assert len(keys) == len(set(keys))
    with open(ROOT / "data" / "mineral-statistics.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    groups = collections.defaultdict(list)
    for o in out:
        if o["year"] == "2025" and o["measure"] == "Production":
            groups[(o["commodity"], ROUNDED.sub("", o["detail"]).strip().lower(), o["unit"])].append(o)
    lead = []
    for (commodity, _, unit), rows in groups.items():
        world = [o for o in rows if o["country"] == "World total" and o["value"]]
        countries = [o for o in rows if o["country"] not in ("World total", "Other countries") and o["value"]]
        if len(world) != 1 or not countries or float(world[0]["value"]) <= 0:
            continue
        listed = sum(float(o["value"]) for o in rows if o["country"] != "World total" and o["value"])
        if listed < 0.5 * float(world[0]["value"]):
            continue  # countries listed under other labels (e.g. talc, where India's output is "steatite"): no fair ranking
        top = max(countries, key=lambda o: float(o["value"]))
        other = sum(float(o["value"]) for o in rows if o["country"] == "Other countries" and o["value"])
        if len(countries) == 1 and other > float(top["value"]):
            continue  # only one country named and the rest lumped together (neon, krypton, xenon): the leader is not known
        detail = top["detail"]
        share = float(top["value"]) / float(world[0]["value"]) * 100
        lead.append([commodity, rows[0]["critical_mineral"], detail, unit, 2025, top["country"], top["value"], world[0]["value"], f"{share:.1f}"])
    # one headline measure per commodity: mine production where USGS gives it, otherwise the first measure listed
    chosen = {}
    for x in sorted(lead, key=lambda x: (x[0], not x[2].startswith("Mine production"))):
        chosen.setdefault(x[0], id(x))
    lead = [x + ["true" if chosen[x[0]] == id(x) else "false"] for x in lead]
    lead.sort(key=lambda x: (-float(x[8]), x[0]))
    with open(ROOT / "data" / "leading-producers.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["commodity", "critical_mineral", "detail", "unit", "year", "leading_country", "leading_country_production", "world_production", "leading_country_share", "headline"])
        w.writerows(lead)
    print(f"{len(out)} rows, {len({o['commodity'] for o in out})} commodities; {len(lead)} leading-producer rows")


if __name__ == "__main__":
    main()
