#!/usr/bin/env python3
"""Verify which 25 Dec 2026 review candidates are still unfixed on the site.
Strips tags to plain text (like the original sweep) and searches for each
'Actual' string. Prints the remaining (still-broken) items."""
import json, re, html, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CANDS = json.load(open(sys.argv[1] if len(sys.argv) > 1 else
                        "/home/eco/.lmstudio/scratchpads/6e7bb3694d49c3bc55f172e8c3684244/python-runs/YDf6/candidates.json"))

def plain(rel):
    t = (ROOT / rel).read_text(encoding="utf-8")
    t = re.sub(r"<[^>]+>", "", t)
    t = html.unescape(t)
    return re.sub(r"[\t\r\n]+", " ", t)

def loc_to_file(loc, book):
    if book == "DOA":
        first = loc.split(":")[0]
        return f"book/doctrine-{first}.html"
    if book == "QA":
        parts = loc.split(":")
        vol = parts[0].lower()           # qa1 / qa2
        if parts[1] == "contents":
            return f"book/{vol}.html"
        if parts[1] == "appendix":
            return f"book/{vol}-appendix.html"
        q = parts[1][1:].lower()          # Q43 -> 43
        return f"book/{vol}-{q}.html"
    return None

remaining, checked = [], 0
for book, rows in CANDS.items():
    for r in rows:
        actual = r["actual"]
        if book == "DOA" and actual.startswith("never will4"):
            continue  # known extraction false positive; HTML has the space
        checked += 1
        if book == "TTL":
            found = None
            for f in sorted(ROOT.glob("book/*.html")) + [ROOT/"index.html"]:
                t = plain(str(f.relative_to(ROOT)))
                if actual in t:
                    found = str(f.relative_to(ROOT)); break
        else:
            rel = loc_to_file(r["loc"], book)
            try:
                t = plain(rel)
            except FileNotFoundError:
                remaining.append(f"{book} {r['loc']}: FILE NOT FOUND {rel}")
                continue
            found = rel if actual in t else None
        if found:
            remaining.append(f"{book} {r['loc']} [{found}]: {actual[:60]!r}")

print(f"checked {checked} candidates; STILL BROKEN: {len(remaining)}")
for line in remaining:
    print("  !!", line)
