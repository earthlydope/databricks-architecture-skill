#!/usr/bin/env python3
"""Readability and icon checks for draw.io files, page by page.

  python3 drawio_lint.py "Architecture.drawio" [more.drawio] [--min-font 12] [--max-icons 30] [--json]

Checks: icon count (density), unlabelled arrows (when the page has no numbered steps), text below the minimum font size (footer
excluded), missing title / legend / footer / as-of date / icon-release note, draw.io's built-in cloud shape libraries (mxgraph.aws4,
mxgraph.azure, img/lib/aws*, azure2: they lag the official packs) and any style that mentions 'databricks' (Databricks artwork needs
Databricks's written permission: see references/icons.md), icons that are not embedded images,
and repeated labels.
Why: reviewers read pages fast; crowded pages, tiny text and unexplained arrows lose marks. draw.io's own AWS libraries are
not the latest official release."""
import argparse, collections, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import drawio_pages

BUILTIN = re.compile(r"mxgraph\.(aws3d|aws3|aws4|aws2|aws|azure)\b|img/lib/(aws\w*|azure2|mscae|clip_art|allied)|databricks", re.I)


def style_val(style, key, default=None):
    m = re.search(r"(?:^|;)" + re.escape(key) + r"=([^;]*)", style or "")
    return m.group(1) if m else default


def is_icon(c):
    s = c["style"]
    return c["vertex"] and ("image=" in s or "shape=mxgraph." in s or "shape=image" in s)


def lint_page(name, cells, min_font, max_icons):
    f = []
    verts = [c for c in cells if c["vertex"]]
    edges = [c for c in cells if c["edge"]]
    icons = [c for c in verts if is_icon(c)]
    texts = [c for c in verts if c["label"]]
    child_labels = collections.defaultdict(list)
    for c in cells:
        if c["label"]:
            child_labels[c["parent"]].append(c["label"])
    if not cells:
        return {"page": name, "findings": [("HIGH", "page could not be decoded or is empty")], "stats": {}}
    H = max((c["y"] + c["h"] for c in verts), default=0) or 1
    steps = [c for c in verts if re.fullmatch(r"\d{1,2}", c["label"] or "") and "ellipse" in c["style"]]
    # density
    if len(icons) > max_icons + 10:
        f.append(("HIGH", f"{len(icons)} icons: far too dense; split the page (target <= {max_icons})"))
    elif len(icons) > max_icons:
        f.append(("MEDIUM", f"{len(icons)} icons: above the {max_icons} readability target"))
    # arrows
    unl = [e for e in edges if not e["label"] and not child_labels.get(e["id"])]
    if edges and not steps and len(unl) / len(edges) > 0.6 and len(edges) > 6:
        f.append(("MEDIUM", f"{len(unl)} of {len(edges)} arrows unlabelled and no numbered steps: number the main steps or label protocol/purpose"))
    # fonts (the footer zone, the lowest 6 percent of the page, is exempt; so are step numbers)
    small = []
    for c in texts:
        if re.fullmatch(r"\d{1,2}", c["label"]):
            continue
        fs = style_val(c["style"], "fontSize")
        try:
            size = float(fs) if fs else 11.0  # draw.io default is 11
        except ValueError:
            continue
        if c["y"] > 0.94 * H:
            continue
        if size < min_font:
            small.append((size, c["label"][:40]))
    if small:
        sev = "HIGH" if min_font >= 12 else "MEDIUM"
        ex = "; ".join(f"{s:g}pt '{l}'" for s, l in sorted(small)[:4])
        f.append((sev, f"{len(small)} text items below {min_font}pt (e.g. {ex})"))
    # title, legend, footer
    big_top = [c for c in texts if (float(style_val(c["style"], "fontSize", 11) or 11) >= 16) and c["y"] < 0.2 * H]
    if not big_top:
        f.append(("HIGH", "no title found at the top (a large text that states the page's answer)"))
    alltext = " ".join(c["label"] for c in texts).lower()
    if edges and not re.search(r"\b(key|legend)\b", alltext):
        f.append(("MEDIUM", "no legend/key for line styles and colours"))
    if not re.search(r"as[ -]of|\b20\d\d\b", alltext):
        f.append(("MEDIUM", "no as-of date on the page"))
    if not re.search(r"icons?\b", alltext):
        f.append(("LOW", "footer does not state the product-name date or the cloud icon release"))
    if edges and not re.search(r"data flow|step", alltext):
        f.append(("LOW", "no numbered data-flow notes"))
    # stencils and non-embedded icons
    builtin = [c for c in icons if BUILTIN.search(c["style"])]
    if builtin:
        ex = sorted({re.search(r"(mxgraph\.[\w.]+|img/lib/[\w/.-]+)", c["style"]).group(1) for c in builtin if re.search(r"(mxgraph\.[\w.]+|img/lib/[\w/.-]+)", c["style"])})[:5]
        f.append(("MEDIUM", f"{len(builtin)} shapes use draw.io's built-in cloud libraries or Databricks artwork ({', '.join(ex) or 'databricks'}): use the official cloud packs; Databricks products are plain tiles unless you hold permission"))
    external = [c for c in icons if re.search(r"image=https?://", c["style"])]
    if external:
        f.append(("MEDIUM", f"{len(external)} icons are linked from the web, not embedded: the file will break offline"))
    # duplicate labels on icons
    lab = collections.Counter(c["label"].split("\n")[0].strip().lower() for c in texts if c["label"] and len(c["label"]) > 3 and not re.fullmatch(r"\d+", c["label"]))
    dups = [k for k, v in lab.items() if v > 2 and len(k) > 3]
    if dups:
        f.append(("LOW", "repeated labels (check they are meant to be the same component): " + ", ".join(dups[:6])))
    stats = {"icons": len(icons), "shapes": len(verts), "arrows": len(edges), "unlabelled_arrows": len(unl), "steps": len(steps),
             "builtin_stencils": len(builtin), "embedded_images": sum(1 for c in icons if "image=data:" in c["style"])}
    return {"page": name, "findings": f, "stats": stats}


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("files", nargs="+")
ap.add_argument("--min-font", type=float, default=10)
ap.add_argument("--max-icons", type=int, default=30)
ap.add_argument("--json", action="store_true")
a = ap.parse_args()
report = []
for path in a.files:
    for name, cells in drawio_pages(path):
        r = lint_page(name, cells, a.min_font, a.max_icons)
        r["file"] = os.path.basename(path)
        report.append(r)
if a.json:
    print(json.dumps(report, indent=1)); sys.exit()
tot = collections.Counter()
for r in report:
    s = r["stats"]
    print(f"\n{r['file']} :: {r['page']}  (icons {s.get('icons','?')}, arrows {s.get('arrows','?')}, numbered steps {s.get('steps','?')}, "
          f"built-in stencils {s.get('builtin_stencils','?')}, embedded images {s.get('embedded_images','?')})")
    for sev, msg in sorted(r["findings"], key=lambda x: ["HIGH", "MEDIUM", "LOW"].index(x[0])):
        print(f"  {sev:6} {msg}"); tot[sev] += 1
    if not r["findings"]:
        print("  OK")
print(f"\nTotal: HIGH {tot['HIGH']}  MEDIUM {tot['MEDIUM']}  LOW {tot['LOW']}")
