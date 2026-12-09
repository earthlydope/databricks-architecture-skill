#!/usr/bin/env python3
"""Do the words, the diagrams and the service register agree?

  python3 consistency_check.py --diagrams arch.drawio net.drawio --text answers.docx [--register service-register.csv]

Reports: services named in the text but on no diagram; services drawn but never explained in the text; old product names; services
missing from the register; 'generally available' claims while the register has non-GA or unknown rows; services AWS lists in
legacy (from the catalogue notes).
Why: reviewers score what the words say; a component drawn but not described earns nothing, and a component described but not
drawn makes the picture look incomplete. Old names suggest stale work."""
import argparse, csv, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import drawio_pages, find_services, read_text

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--diagrams", nargs="+", required=True)
ap.add_argument("--text", nargs="+", required=True)
ap.add_argument("--register")
ap.add_argument("--ignore", nargs="*", default=[], help="service names to leave out of the diff")
a = ap.parse_args()

dtext, labels = "", []
for f in a.diagrams:
    for _, cells in drawio_pages(f):
        for c in cells:
            if c["label"]:
                labels.append(c["label"]); dtext += "\n" + c["label"]
ttext = "\n".join(read_text(f) for f in a.text)
D = find_services(dtext, labels)
T = find_services(ttext)
ign = set(a.ignore)
only_t = sorted(set(T) - set(D) - ign)
only_d = sorted(set(D) - set(T) - ign)
print(f"Services on diagrams: {len(D)}   in text: {len(T)}   in both: {len(set(D) & set(T))}")
print("\nIn the TEXT but on NO diagram (draw them, or drop them from the text):")
for s in only_t or ["(none)"]:
    print("  -", s if s == "(none)" else f"{s}  [{T[s]['category']}]")
print("\nOn a DIAGRAM but NOT explained in the text (explain them, or remove them from the picture):")
for s in only_d or ["(none)"]:
    print("  -", s if s == "(none)" else f"{s}  [{D[s]['category']}]")
olds = sorted({(s, o) for src in (D, T) for s, v in src.items() for o in v["old_names"]})
print("\nOld product names in use (replace with the current name):")
for s, o in olds or [("(none)", "")]:
    print("  -", s if s == "(none)" else f"'{o}' -> {s}")

if a.register:
    with open(a.register, newline="", encoding="utf8") as f:
        rows = list(csv.DictReader(f))
    reg = {r["service"] for r in rows}
    missing = sorted((set(D) | set(T)) - reg - ign)
    print("\nNamed in diagrams or text but MISSING from the register:")
    for s in missing or ["(none)"]:
        print("  -", s)
    nonga = [r for r in rows if r.get("status") != "GA"]
    if re.search(r"generally available|general availability", ttext, re.I) and nonga:
        print("\nHIGH: the text claims general availability, but these register rows are not confirmed GA:")
        for r in nonga:
            print(f"  - {r['service']} {r.get('feature_or_sku','')}: {r.get('status') or 'blank'}")
elif re.search(r"generally available|general availability", ttext, re.I):
    print("\nNOTE: the text claims general availability. Run with --register to check every service has a dated GA source.")
