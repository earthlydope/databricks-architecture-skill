#!/usr/bin/env python3
"""Current and former Databricks product names, from Databricks's own rename table.

  python3 dbx_names.py refresh                  # download the table -> references/product-names.json
  python3 dbx_names.py status "Delta Sharing"   # current name for a former name (or the reverse)
  python3 dbx_names.py list
  python3 dbx_names.py check <file...>          # scan diagrams, .docx, .md for former names

Source: https://docs.databricks.com/aws/en/resources/product-name-changes.md ("Renamed and deprecated Databricks product names").
Why: Databricks renamed many products in 2026 (Databricks Assistant -> Genie Code, Delta Sharing -> OpenSharing, Vector Search -> AI Search,
Genie Spaces -> Genie Agents, Databricks Asset Bundles -> Declarative Automation Bundles ...). Former names still appear in older content,
code and APIs, and the Databricks marketing site lags the documentation. A former name on a page signals stale work."""
import argparse, datetime, json, os, re, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "references", "product-names.json"))
URL = "https://docs.databricks.com/aws/en/resources/product-name-changes.md"
UA = {"User-Agent": "Mozilla/5.0 (architecture name check)"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read().decode("utf8", "ignore")


def strip_md(s):
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    return re.sub(r"\s+", " ", s).strip()


def cmd_refresh(a):
    md = get(URL)
    rows = []
    for line in md.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or set("".join(cells)) <= set("- :") or cells[0].lower().startswith("current name"):
            continue
        rows.append({"current": strip_md(cells[0]), "former": [x.strip() for x in strip_md(cells[1]).split(",") if x.strip()]})
    data = {"fetched_on": datetime.date.today().isoformat(), "source": URL.replace(".md", ""), "names": rows}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print(f"{OUT}: {len(rows)} current names, {sum(len(r['former']) for r in rows)} former names (fetched {data['fetched_on']})")


def load():
    if not os.path.exists(OUT):
        sys.exit("No name snapshot. Run: python3 dbx_names.py refresh")
    return json.load(open(OUT))


def norm(s):
    return re.sub(r"[^a-z0-9+]", "", s.lower())


def cmd_status(a):
    d = load()
    q = norm(a.name)
    found = False
    for r in d["names"]:
        if q == norm(r["current"]) or q in {norm(x) for x in r["former"]}:
            found = True
            print(f"{r['current']}  <-  formerly: {', '.join(r['former'])}")
    if not found:
        for r in d["names"]:
            if q and (q in norm(r["current"]) or any(q in norm(x) for x in r["former"])):
                found = True
                print(f"(partial) {r['current']}  <-  formerly: {', '.join(r['former'])}")
    if not found:
        print(f"'{a.name}' is not in Databricks's rename table (fetched {d['fetched_on']}): no rename announced there. Not proof the name is current: check the release notes.")
    else:
        print(f"[Databricks rename table fetched {d['fetched_on']}; {d['source']}]")


def cmd_list(a):
    for r in load()["names"]:
        print(f"{r['current']}  <-  {', '.join(r['former'])}")


def cmd_check(a):
    sys.path.insert(0, HERE)
    from _common import read_text
    d = load()
    text = "\n".join(read_text(f) for f in a.files)
    hits = 0
    for r in d["names"]:
        for fm in r["former"]:
            if len(fm) < 5 or fm.lower() == r["current"].lower():
                continue
            if re.search(r"(?<![A-Za-z0-9])" + re.escape(fm) + r"(?![A-Za-z0-9])", text, re.I):
                hits += 1
                print(f"former name '{fm}' -> current '{r['current']}'")
    print(f"\n{hits} former name(s) found (snapshot {d['fetched_on']})." + (" Replace them, or keep one where the audience still uses it and say so." if hits else ""))


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = ap.add_subparsers(dest="cmd", required=True)
p = sub.add_parser("refresh"); p.set_defaults(fn=cmd_refresh)
p = sub.add_parser("status"); p.add_argument("name"); p.set_defaults(fn=cmd_status)
p = sub.add_parser("list"); p.set_defaults(fn=cmd_list)
p = sub.add_parser("check"); p.add_argument("files", nargs="+"); p.set_defaults(fn=cmd_check)
a = ap.parse_args(); a.fn(a)
