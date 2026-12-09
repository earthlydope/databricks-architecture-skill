#!/usr/bin/env python3
"""Build a Databricks architecture diagram (draw.io, PNG, PDF, SVG) from a JSON spec.

  python3 build_diagram.py spec.json --out out/name [--export png,pdf,svg] [--scale 2] [--no-lint]
  python3 build_diagram.py --example > spec.json          # print a small example spec
  python3 build_diagram.py --icons "aws:Amazon S3"        # show how a cloud icon name resolves

Databricks products are drawn as plain labelled tiles, coloured by product category, because Databricks publishes no diagram icon set and its brand terms
require a permission request for any use of its logos or artwork (references/icons.md). Cloud services use the official AWS or Azure icons, read from the sibling
AWS Architecture and Azure Architecture skills (scripts/icon_packs.py). Names: Databricks product names are checked against the catalogue and Databricks's rename
table, and a former name draws a LAYOUT warning.

Output: <out>.drawio (editable, cloud icons embedded) and, with --export, <out>.png / .pdf / .svg made with the draw.io desktop command line (`drawio` on the
PATH, or /Applications/draw.io.app). Edges are explicit poly-lines: the picture is exactly what the spec says.

Spec (JSON). Everything is optional except title and the pages' content:
{ "title": "...answer-style title", "subtitle": "scope line", "kicker": "small label", "page": "A3" | "A4" | {"w":1587,"h":1123},
  "footer": {"doc": "Document name", "ref": "Page ref", "version": "v1.0", "asof": "auto" | "2026-12-09", "cloud": "AWS"},
  "grid": {"dx": 150, "dy": 130, "pad": 28, "head": 40},               # default cell grid for nodes placed with "at": [col, row]
  "groups": [ {"id": "cp", "type": "control-plane", "label": "Databricks control plane", "x": 40, "y": 110, "w": 500, "h": 300, "parent": null} ],
  "nodes":  [ {"id": "uc", "product": "Unity Catalog", "label": "Unity Catalog", "sub": "governance", "parent": "cp", "at": [1, 0]},
              {"id": "s3", "icon": "aws:Amazon S3", "label": "Amazon S3", "sub": "managed storage", "x": 500, "y": 200},
              {"id": "ext", "kind": "external", "label": "Source systems", "x": 60, "y": 200} ],
  "edges":  [ {"from": "ext", "to": "uc", "step": 1, "label": "HTTPS", "style": "solid|dashed|dotted", "both": false,
               "via": [[300, 320]], "from_side": "r", "to_side": "l", "note": "text for the data-flow key", "badge_t": 0.3} ],
  "legend": true, "steps_title": "Data flow", "notes": ["optional lines above the key"] }
Group types: databricks-account, control-plane, serverless-plane, classic-plane, workspace, metastore, cloud-account, network, storage, external, lane, generic.
Nodes: "product": a Databricks product name (tile coloured by its catalogue category; "category" overrides); "icon": "aws:<name>", "azure:<name>" or "user:<name>"
(official cloud icon, or a file you mapped yourself in assets/icons/user/map.json); "kind": "external" for a customer or third-party box. An unknown cloud icon name
stops the build with suggestions: never a silent guess."""
import argparse, base64, datetime, html, json, math, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from icon_packs import Packs

FONT = "Arial"
TXT, SUB, LINE = "#1F2937", "#5B6573", "#1F2937"
PAGES = {"A3": (1587, 1123), "A4": (1123, 794)}
GROUPS = {  # type: (stroke, dashed, fill)
    "databricks-account": ("#475569", False, "#F8FAFC"), "control-plane": ("#52606D", True, "#F1F5F9"),
    "serverless-plane": ("#0F766E", True, "#F0FDFA"), "classic-plane": ("#0369A1", False, "#F0F9FF"),
    "workspace": ("#1D4ED8", False, "none"), "metastore": ("#B45309", False, "#FFFBEB"),
    "cloud-account": ("#374151", False, "none"), "network": ("#6D28D9", True, "none"), "storage": ("#15803D", False, "none"),
    "external": ("#9CA3AF", True, "none"), "lane": ("#CBD5E1", False, "#F8FAFC"), "generic": ("#7D8998", True, "none"),
}
CAT_COLORS = {  # own palette, not Databricks brand colours
    "Platform": "#52606D", "Compute": "#0F766E", "Data engineering": "#1D4ED8", "SQL and analytics": "#0E7490", "Governance": "#B45309",
    "AI and ML": "#7C3AED", "Apps and operational data": "#15803D", "Sharing": "#BE185D", "Admin": "#475569", "Developer tools": "#6B7280",
    "Other renamed": "#6B7280", "External": "#9CA3AF",
}


class Products:
    """Databricks product names: category, abbreviation, former-name warnings."""
    def __init__(self):
        try:
            self.cat = json.load(open(os.path.join(HERE, "catalogue.json")))["services"]
        except Exception:
            self.cat = []
        self.byname, self.byold = {}, {}
        for s in self.cat:
            for n in [s["name"]] + s["aliases"] + s["label_aliases"]:
                self.byname.setdefault(self._n(n), s)
            for n in s["old_names"]:
                self.byold.setdefault(self._n(n), s)

    @staticmethod
    def _n(s):
        return re.sub(r"[^a-z0-9+]", "", s.lower())

    def find(self, q):
        return self.byname.get(self._n(q))

    def former(self, q):
        return self.byold.get(self._n(q))


# ----------------------------------------------------------------------------------------------- helpers
def esc(s):
    return html.escape(s, quote=True)


def text_w(s, size=12):
    return int(sum((0.62 if c.isupper() or c.isdigit() else 0.5) for c in s) * size) + 6


def wrap(s, width_px, size=12):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_w(t, size) <= width_px or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines or [""]


class Canvas:
    def __init__(self, pid, name, w, h):
        self.pid, self.name, self.w, self.h = pid, name, w, h
        self.cells, self.n = [], 1
        self.boxes = {}  # id -> (x,y,w,h) of icon boxes for collision checks

    def nid(self):
        self.n += 1
        return f"{self.pid}-{self.n}"

    def vertex(self, x, y, w, h, value, style, parent="1", cid=None):
        cid = cid or self.nid()
        self.cells.append(f'<mxCell id="{cid}" value="{esc(value)}" style="{esc(style)}" vertex="1" parent="{parent}">'
                          f'<mxGeometry x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" as="geometry"/></mxCell>')
        return cid

    def text(self, x, y, w, h, value, size=12, color=TXT, align="left", valign="top", bold=False, italic=False, parent="1", extra=""):
        st = (f"text;html=1;whiteSpace=wrap;fontFamily={FONT};fontSize={size};fontColor={color};align={align};verticalAlign={valign};"
              f"spacing=0;spacingLeft=0;spacingRight=0;fontStyle={(1 if bold else 0) + (2 if italic else 0)};{extra}")
        return self.vertex(x, y, w, h, value, st, parent)

    def edge(self, pts, color=LINE, width=2, dashed=None, start=False, end=True):
        cid = self.nid()
        style = (f"html=1;rounded=0;endArrow={'open' if end else 'none'};endFill=0;endSize=8;startArrow={'open' if start else 'none'};"
                 f"startFill=0;startSize=8;strokeColor={color};strokeWidth={width};")
        if dashed == "dashed":
            style += "dashed=1;dashPattern=8 4;"
        elif dashed == "dotted":
            style += "dashed=1;dashPattern=2 4;"
        mid = "".join(f'<mxPoint x="{x:.1f}" y="{y:.1f}"/>' for x, y in pts[1:-1])
        geo = (f'<mxGeometry relative="1" as="geometry"><mxPoint x="{pts[0][0]:.1f}" y="{pts[0][1]:.1f}" as="sourcePoint"/>'
               f'<mxPoint x="{pts[-1][0]:.1f}" y="{pts[-1][1]:.1f}" as="targetPoint"/>'
               + (f'<Array as="points">{mid}</Array>' if mid else "") + "</mxGeometry>")
        self.cells.append(f'<mxCell id="{cid}" value="" style="{esc(style)}" edge="1" parent="1">{geo}</mxCell>')
        return cid

    def xml(self):
        return (f'<diagram id="{self.pid}" name="{esc(self.name)}"><mxGraphModel dx="0" dy="0" grid="0" gridSize="10" guides="1" tooltips="1" '
                f'connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{self.w}" pageHeight="{self.h}" math="0" shadow="0" background="#FFFFFF">'
                f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(self.cells) + "</root></mxGraphModel></diagram>")


# ----------------------------------------------------------------------------------------------- page builder
def build_page(spec, idx, icons, warnings, prods):
    pw, ph = spec.get("page", "A3"), None
    if isinstance(pw, dict):
        pw, ph = pw["w"], pw["h"]
    else:
        pw, ph = PAGES.get(pw, PAGES["A3"])
    cv = Canvas(f"p{idx}", spec.get("name") or spec.get("title", f"Page {idx}")[:40], pw, ph)
    g = {"dx": 150, "dy": 130, "pad": 28, "head": 40}
    g.update(spec.get("grid", {}))
    ICON = int(spec.get("icon_size", 56))
    footer = spec.get("footer", {})
    asof = footer.get("asof", "auto")
    if asof == "auto":
        asof = datetime.date.today().isoformat()
    cats_used = {}

    # --- header
    cv.text(32, 22, pw - 64, 18, (spec.get("kicker") or "").upper(), size=12, color="#1D4ED8", bold=True)
    cv.text(32, 40, pw - 64, 32, esc(spec["title"]), size=22, bold=True)
    if spec.get("subtitle"):
        cv.text(32, 74, pw - 64, 20, esc(spec["subtitle"]), size=13, color=SUB)

    groups = {x["id"]: dict(x) for x in spec.get("groups", [])}
    nodes = {x["id"]: dict(x) for x in spec.get("nodes", [])}
    for gr in groups.values():
        gr.setdefault("type", "generic")
        if gr["type"] not in GROUPS:
            raise SystemExit(f"group '{gr['id']}': unknown type '{gr['type']}'")

    def gdef(gr):
        return GROUPS[gr["type"]] + (None,)

    # --- node geometry (grid placement relative to parent)
    def origin(parent):
        if parent and parent in groups:
            gx = groups[parent]
            gg = dict(g); gg.update(gx.get("grid", {}))
            return gx.get("x", 0) + gg["pad"], gx.get("y", 0) + gg["head"], gg
        return g["pad"], 110, g
    for n in nodes.values():
        if "x" not in n:
            if "at" not in n:
                raise SystemExit(f"node '{n['id']}': give x,y or at:[col,row]")
            ox, oy, gg = origin(n.get("parent"))
            n["x"] = ox + n["at"][0] * gg["dx"] + (gg["dx"] - ICON) / 2 - gg["pad"] / 2 + (n.get("dx", 0))
            n["y"] = oy + n["at"][1] * gg["dy"] + n.get("dy", 0)
        n.setdefault("size", ICON)

    # --- fit groups to children when w/h are missing
    def children_boxes(gid):
        bs = [(n["x"] - 6, n["y"] - 4, n["x"] + n["size"] + 6, n["y"] + n["size"] + 4 + 16 * (1 + (1 if n.get("sub") else 0)) + 14)
              for n in nodes.values() if n.get("parent") == gid]
        for c in groups.values():
            if c.get("parent") == gid:
                fit(c)
                bs.append((c["x"], c["y"], c["x"] + c["w"], c["y"] + c["h"]))
        return bs

    def fit(gr):
        if "w" in gr and "h" in gr:
            return
        bs = children_boxes(gr["id"])
        gg = dict(g); gg.update(gr.get("grid", {}))
        if "x" not in gr or "y" not in gr:
            raise SystemExit(f"group '{gr['id']}': give x and y")
        if bs:
            gr.setdefault("w", max(b[2] for b in bs) - gr["x"] + gg["pad"] / 2 + 8)
            gr.setdefault("h", max(b[3] for b in bs) - gr["y"] + gg["pad"] / 2 + 6)
        else:
            gr.setdefault("w", 200); gr.setdefault("h", 120)
    for gr in groups.values():
        fit(gr)

    # --- draw groups outermost first (z-order by nesting depth)
    def depth(gr):
        d, p = 0, gr.get("parent")
        while p:
            d += 1; p = groups[p].get("parent") if p in groups else None
        return d
    cv.boxes_groups = {}
    for gr in sorted(groups.values(), key=depth):
        col, dashed, fill, _ = gdef(gr)
        st = f"rounded=0;html=1;whiteSpace=wrap;fillColor={fill};strokeColor={col};strokeWidth=1.5;" + ("dashed=1;dashPattern=6 4;" if dashed else "")
        cv.vertex(gr["x"], gr["y"], gr["w"], gr["h"], "", st, cid=f"g-{gr['id']}")
        lx = gr["x"] + 10
        cv.text(lx, gr["y"] + 7, gr["w"] - 20, 20, "<b>" + esc(gr.get("label", "")) + "</b>", size=12)
        cv.boxes_groups[gr["id"]] = (gr["x"], gr["y"], gr["w"], gr["h"])
        if gr.get("sub"):
            cv.text(lx, gr["y"] + 25, gr["w"] - 20, 16, esc(gr["sub"]), size=12, color=SUB)

    # --- nodes
    label_boxes = {}
    for n in nodes.values():
        s = n["size"]
        entry = None
        if n.get("icon") and n["icon"].lower() not in ("none", "tile"):
            entry = icons.resolve(n["icon"])  # raises KeyError with suggestions
        label_w = int(n.get("label_w", max(s + 70, 120)))
        lines = wrap(n.get("label", n.get("product", "")), label_w - 4)
        if len(lines) > 2:
            warnings.append(f"node '{n['id']}': label wraps to {len(lines)} lines; two at most. Shorten it.")
        lab = "<b>" + "<br>".join(esc(l) for l in lines) + "</b>"
        if n.get("sub"):
            lab += f'<br><font color="{SUB}">' + "<br>".join(esc(l) for l in wrap(n["sub"], label_w - 4)) + "</font>"
        nlines = len(lines) + (len(wrap(n["sub"], label_w - 4)) if n.get("sub") else 0)
        if entry:
            data = open(entry["file"], "rb").read()
            uri = "data:image/svg+xml," + base64.b64encode(data).decode()  # draw.io style syntax: no ';base64' (';' ends a style item)
            cv.vertex(n["x"], n["y"], s, s, "", f"shape=image;image={uri};aspect=fixed;imageAspect=0;html=1;", cid=f"n-{n['id']}")
        else:
            pname = n.get("product") or n.get("label", "")
            prod = prods.find(pname)
            old = prods.former(pname) or prods.former(n.get("label", ""))
            if old and not prod:
                warnings.append(f"node '{n['id']}': '{pname}' is a former Databricks name; current name is '{old['name']}'")
                prod = old
            if n.get("product") and not prod and not n.get("category"):
                warnings.append(f"node '{n['id']}': product '{pname}' is not in the catalogue; tile drawn in the neutral colour (check the spelling or set \"category\")")
            if n.get("kind") == "external":
                cat = "External"
            else:
                cat = n.get("category") or (prod["category"] if prod else "External")
            col = CAT_COLORS.get(cat, "#6B7280")
            cats_used[cat] = col
            base = prod["name"] if prod else pname
            ws = [w for w in re.findall(r"[A-Za-z0-9+]+", base) if w.lower() not in ("databricks", "apache", "the", "of", "and")] or ["?"]
            if len(ws) == 1:
                ab = (ws[0] if len(ws) == 1 and ws[0].isupper() and len(ws[0]) <= 3 else ws[0][:2]).upper()
            else:
                ab = "".join(w[0] for w in ws[:2]).upper()
            ab = n.get("abbr") or ab
            cv.vertex(n["x"], n["y"], s, s, ab, f"rounded=1;arcSize=14;html=1;fillColor={col};strokeColor=#FFFFFF;strokeWidth=1;"
                      f"fontFamily={FONT};fontSize=16;fontStyle=1;fontColor=#FFFFFF;align=center;verticalAlign=middle;", cid=f"n-{n['id']}")
        lh = 15 * nlines + 4
        cv.text(n["x"] + s / 2 - label_w / 2, n["y"] + s + 3, label_w, lh, lab, size=12, align="center", valign="top")
        cv.boxes[n["id"]] = (n["x"], n["y"], s, s)
        label_boxes[n["id"]] = (n["x"] + s / 2 - label_w / 2, n["y"] + s + 3, label_w, lh)
        # containment check
        p = n.get("parent")
        if p and p in groups:
            gx, gy, gw, gh = cv.boxes_groups[p]
            if n["x"] < gx or n["y"] < gy or n["x"] + s > gx + gw or n["y"] + s + lh > gy + gh:
                warnings.append(f"node '{n['id']}' sticks out of group '{p}'")

    # --- edges
    def box_of(i):
        if i in nodes:
            x, y, w, h = cv.boxes[i]
            lx, ly, lw, lh = label_boxes[i]
            return x, y, w, h, ly + lh - (y + h)  # extra height for the label under the icon
        if i in groups:
            x, y, w, h = cv.boxes_groups[i]
            return x, y, w, h, 0
        raise SystemExit(f"edge refers to unknown id '{i}'")

    def anchor(i, side):
        x, y, w, h, lab = box_of(i)
        return {"r": (x + w, y + h / 2), "l": (x, y + h / 2), "t": (x + w / 2, y), "b": (x + w / 2, y + h + lab)}[side]

    def route(e):
        a, b = e["from"], e["to"]
        ax, ay, aw, ah, al = box_of(a)
        bx, by, bw, bh, bl = box_of(b)
        acx, acy, bcx, bcy = ax + aw / 2, ay + ah / 2, bx + bw / 2, by + bh / 2
        dx, dy = bcx - acx, bcy - acy
        fs, ts = e.get("from_side"), e.get("to_side")
        if not fs or not ts:
            if abs(dx) >= abs(dy):
                fs, ts = ("r", "l") if dx >= 0 else ("l", "r")
            else:
                fs, ts = ("b", "t") if dy >= 0 else ("t", "b")
        p0, p1 = anchor(a, fs), anchor(b, ts)
        pad = 4
        p0 = {"r": (p0[0] + pad, p0[1]), "l": (p0[0] - pad, p0[1]), "t": (p0[0], p0[1] - pad), "b": (p0[0], p0[1] + pad)}[fs]
        p1 = {"r": (p1[0] + pad + 2, p1[1]), "l": (p1[0] - pad - 2, p1[1]), "t": (p1[0], p1[1] - pad - 2), "b": (p1[0], p1[1] + pad + 2)}[ts]
        if e.get("via"):
            return [p0] + [tuple(v) for v in e["via"]] + [p1]
        horiz0, horiz1 = fs in "lr", ts in "lr"
        if horiz0 and horiz1:
            if abs(p0[1] - p1[1]) < 6:
                return [p0, (p1[0], p0[1])]
            mx = (p0[0] + p1[0]) / 2
            return [p0, (mx, p0[1]), (mx, p1[1]), p1]
        if not horiz0 and not horiz1:
            if abs(p0[0] - p1[0]) < 6:
                return [p0, (p0[0], p1[1])]
            my = (p0[1] + p1[1]) / 2
            return [p0, (p0[0], my), (p1[0], my), p1]
        return [p0, (p1[0], p0[1]), p1] if horiz0 else [p0, (p0[0], p1[1]), p1]

    def seg_hits_box(p, q, box, skip_pad=2):
        x, y, w, h = box
        x0, x1, y0, y1 = x + skip_pad, x + w - skip_pad, y + skip_pad, y + h - skip_pad
        if abs(p[0] - q[0]) < 0.5:  # vertical
            return x0 < p[0] < x1 and max(min(p[1], q[1]), y0) < min(max(p[1], q[1]), y1)
        if abs(p[1] - q[1]) < 0.5:
            return y0 < p[1] < y1 and max(min(p[0], q[0]), x0) < min(max(p[0], q[0]), x1)
        return False

    steps = []
    callouts = []
    for k, e in enumerate(spec.get("edges", [])):
        pts = route(e)
        style = e.get("style", "solid")
        cv.edge(pts, color=e.get("color", LINE), dashed=None if style == "solid" else style, start=e.get("both", False))
        for i in range(len(pts) - 1):
            for nid_, box in list(cv.boxes.items()) + list(label_boxes.items()):
                if nid_ in (e["from"], e["to"]) and box in (cv.boxes.get(nid_), ):
                    continue
                if nid_ in (e["from"], e["to"]):
                    continue
                if seg_hits_box(pts[i], pts[i + 1], box):
                    warnings.append(f"edge {e['from']}->{e['to']} runs through node/label '{nid_}': add via points or move nodes")
        lens = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        total = sum(lens) or 1
        def at(frac):
            d, acc = total * frac, 0
            for i, L in enumerate(lens):
                if acc + L >= d:
                    t = (d - acc) / (L or 1)
                    return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t, i)
                acc += L
            return (pts[-1][0], pts[-1][1], len(lens) - 1)
        li = max(range(len(lens)), key=lambda i: lens[i])
        last = len(lens) - 1

        def on_seg(i, t):
            return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t)
        # callout: on the last segment (different arrows fanning out of one icon then get different positions)
        bt = e.get("badge_t", 0.3 if lens[last] >= 60 else 0.5)
        if e.get("step") is not None:
            if "at" in e:
                fx, fy, _ = at(e["at"])
            else:
                fx, fy = on_seg(last, bt)
            callouts.append((fx, fy, e["step"]))
            steps.append((e["step"], e.get("note") or e.get("label") or ""))
        if e.get("label"):
            lt = 0.68 if (li == last and e.get("step") is not None) else 0.5
            mx, my = on_seg(li, lt)
            w = text_w(e["label"], 12) + 8
            vertical = abs(pts[li][0] - pts[li + 1][0]) < 0.5
            ox, oy = (0, 0) if e.get("label_on_line", True) else ((w / 2 + 8, 0) if vertical else (0, -12))
            cv.text(mx - w / 2 + ox, my - 8 + oy, w, 16, esc(e["label"]), size=12, color="#3B4A5A", align="center", valign="middle", italic=True,
                    extra="labelBackgroundColor=#FFFFFF;")
    for fx, fy, n in callouts:
        cv.vertex(fx - 11, fy - 11, 22, 22, str(n), f"ellipse;html=1;fillColor=#000000;strokeColor=#FFFFFF;strokeWidth=1.5;fontColor=#FFFFFF;fontSize=12;fontStyle=1;"
                  f"fontFamily={FONT};align=center;verticalAlign=middle;spacing=0;")

    # --- data-flow key, legend, footer
    H = ph
    top = H - 196
    uniq = {}
    for n_, note_ in sorted(steps, key=lambda t: (t[0], not t[1])):  # a non-empty note wins when a step number is shared
        uniq.setdefault(n_, note_)
    steps = sorted(uniq.items())
    kx, kw = 32, pw - 64
    legend_w = 720 if spec.get("legend", True) else 0
    if steps:
        bw = kw - legend_w - (16 if legend_w else 0)
        cv.vertex(kx, top, bw, 150, "", "rounded=0;html=1;fillColor=#FFFFFF;strokeColor=#D5D9DE;")
        cv.text(kx + 12, top + 8, 300, 18, "<b>" + esc(spec.get("steps_title", "Data flow")) + "</b>", size=13)
        cols = 2 if len(steps) > 4 else 1
        cw = (bw - 24 - (cols - 1) * 20) / cols
        hs = [max(1, len(wrap(note, cw - 30, 12))) * 15 + 7 for _, note in steps]
        # fill the first column to about half the total height, then the next
        half = sum(hs) / cols
        col, ycur, placed = 0, 0, []
        for h_ in hs:
            if col < cols - 1 and ycur + h_ / 2 > half + 1:
                col, ycur = col + 1, 0
            placed.append((col, ycur, h_)); ycur += h_
        for (n, note), (c, yo, h_) in zip(steps, placed):
            xx, yy = kx + 12 + c * (cw + 20), top + 34 + yo
            cv.vertex(xx, yy + 1, 18, 18, str(n), f"ellipse;html=1;fillColor=#000000;strokeColor=#FFFFFF;fontColor=#FFFFFF;fontSize=12;fontStyle=1;fontFamily={FONT};"
                      f"align=center;verticalAlign=middle;spacing=0;")
            cv.text(xx + 26, yy, cw - 28, h_, esc(note), size=12)
        if max((yo + h_) for _, yo, h_ in placed) > 112:
            warnings.append("the data-flow key overflows its box: shorten the notes or use fewer steps")
    if spec.get("legend", True):
        lx = kx + kw - legend_w
        cv.vertex(lx, top, legend_w, 150, "", "rounded=0;html=1;fillColor=#FFFFFF;strokeColor=#D5D9DE;")
        cv.text(lx + 12, top + 8, 200, 18, "<b>Key</b>", size=13)
        items = [("solid", "Request or data flow"), ("dashed", "Asynchronous or event"), ("dotted", "Control, identity or telemetry")]
        for j, (sty, txt) in enumerate(items):
            yy = top + 40 + j * 24
            cv.edge([(lx + 14, yy), (lx + 74, yy)], dashed=None if sty == "solid" else sty)
            cv.text(lx + 86, yy - 9, 200, 18, esc(txt), size=12, valign="middle")
        cv.vertex(lx + 14, top + 108, 18, 18, "1", f"ellipse;html=1;fillColor=#000000;strokeColor=#FFFFFF;fontColor=#FFFFFF;fontSize=12;fontStyle=1;"
                  f"fontFamily={FONT};align=center;verticalAlign=middle;spacing=0;")
        cv.text(lx + 86, top + 108, 200, 18, "Step, see Data flow", size=12, valign="middle")
        # product categories actually drawn: two columns of up to four
        cx = lx + 290
        cv.text(cx, top + 8, 400, 18, "<b>Tile colour = product category</b>", size=13)
        for j, (cat, col) in enumerate(sorted(cats_used.items())[:8]):
            cc, rr = divmod(j, 4)
            xx, yy = cx + cc * 215, top + 36 + rr * 24
            cv.vertex(xx, yy + 2, 14, 14, "", f"rounded=1;arcSize=20;html=1;fillColor={col};strokeColor=#FFFFFF;")
            cv.text(xx + 22, yy, 190, 18, esc(cat if cat != "External" else "Customer or third party"), size=12, valign="middle")
    for j, ln in enumerate(spec.get("notes", [])):
        cv.text(32, top - 22 - 18 * (len(spec["notes"]) - 1 - j), pw - 64, 18, esc(ln), size=12, color=SUB)
    cv.edge([(32, H - 38), (pw - 32, H - 38)], color="#D5D9DE", width=1, end=False)
    parts = [footer.get("doc", ""), footer.get("ref", ""), footer.get("version", ""), f"As of {asof}",
             f"Databricks product names as of {asof} (docs.databricks.com)"]
    if footer.get("cloud"):
        parts.append(f"Cloud: {footer['cloud']}")
    parts += [("Icons: " + ", ".join(icons.footer())) if icons.footer() else ""]
    parts.append("Databricks products drawn as plain tiles: no Databricks logos or artwork")
    foot = " · ".join(x for x in parts if x)
    cv.text(32, H - 32, pw - 64, 28, esc(foot), size=10, color="#6B7480", extra="spacingTop=2;")
    return cv


# ----------------------------------------------------------------------------------------------- export + CLI
def find_drawio():
    for c in (shutil.which("drawio"), "/opt/homebrew/bin/drawio", "/Applications/draw.io.app/Contents/MacOS/draw.io",
              "/usr/local/bin/drawio", "C:/Program Files/draw.io/draw.io.exe"):
        if c and os.path.exists(c):
            return c
    return None


def export(path, fmts, scale, pages):
    exe = find_drawio()
    if not exe:
        print("draw.io desktop not found: open the .drawio in draw.io and use File > Export, or install it (brew install --cask drawio).")
        return
    base = os.path.splitext(path)[0]
    one_based = True  # draw.io desktop 27.0.2+ numbers pages from 1, older versions from 0
    try:
        v = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=60).stdout.strip().split(".")
        one_based = tuple(int(x) for x in (v + ["0", "0"])[:3]) >= (27, 0, 2)
    except Exception:
        pass
    for f in fmts:
        if f == "pdf":
            cmd = [exe, "-x", "-f", "pdf", "-a", "-o", base + ".pdf", path]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            print("pdf:", base + ".pdf" if os.path.exists(base + ".pdf") else r.stderr[-300:], flush=True)
            continue
        for i in range(pages):
            out = f"{base}.{f}" if pages == 1 else f"{base}-{i + 1}.{f}"
            cmd = [exe, "-x", "-f", f, "-p", str(i + (1 if one_based else 0)), "-b", "10", "-o", out, path] + (["-s", str(scale)] if f == "png" else [])
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            print(f"{f}:", out if os.path.exists(out) else r.stderr[-300:], flush=True)


EXAMPLE = {
    "title": "Source data lands in S3, is governed by Unity Catalog and served to SQL users",
    "subtitle": "Example only: one workspace on AWS",
    "footer": {"doc": "Example architecture", "ref": "Page 1", "version": "v0.1", "cloud": "AWS"},
    "groups": [{"id": "ws", "type": "workspace", "label": "Databricks workspace", "x": 330, "y": 110, "w": 700, "h": 330}],
    "nodes": [{"id": "src", "kind": "external", "label": "Source systems", "x": 60, "y": 250},
              {"id": "s3", "icon": "aws:Amazon S3", "label": "Amazon S3", "sub": "landing files", "x": 230, "y": 250},
              {"id": "pl", "product": "Lakeflow pipelines", "label": "Lakeflow pipelines", "sub": "bronze, silver, gold", "parent": "ws", "x": 400, "y": 250, "label_w": 130},
              {"id": "uc", "product": "Unity Catalog", "label": "Unity Catalog", "sub": "governance", "parent": "ws", "x": 650, "y": 160},
              {"id": "sql", "product": "Databricks SQL", "label": "Databricks SQL", "sub": "SQL warehouse", "parent": "ws", "x": 650, "y": 340, "label_w": 130},
              {"id": "bi", "kind": "external", "label": "BI users", "x": 1090, "y": 340}],
    "edges": [{"from": "src", "to": "s3", "step": 1, "note": "Files and events land in object storage."},
              {"from": "s3", "to": "pl", "step": 2, "note": "A pipeline ingests them with Auto Loader."},
              {"from": "pl", "to": "uc", "step": 3, "style": "dotted", "note": "Tables are registered and governed in Unity Catalog."},
              {"from": "pl", "to": "sql", "step": 4, "note": "Gold tables are queried through a SQL warehouse."},
              {"from": "sql", "to": "bi", "step": 5, "note": "BI users connect to the warehouse."}]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?")
    ap.add_argument("--out", help="output path without extension")
    ap.add_argument("--export", default="", help="comma list: png,pdf,svg")
    ap.add_argument("--scale", type=float, default=2)
    ap.add_argument("--no-lint", action="store_true")
    ap.add_argument("--example", action="store_true")
    ap.add_argument("--icons", help="show how a name resolves")
    a = ap.parse_args()
    if a.example:
        print(json.dumps(EXAMPLE, indent=1)); return
    icons = Packs()
    prods = Products()
    if a.icons:
        try:
            e = icons.resolve(a.icons)
            print(f"{e['pack']}: {e['name']}  {e['file']}")
        except KeyError as ex:
            print(ex.args[0])
        return
    if not a.spec or not a.out:
        ap.error("give a spec file and --out")
    spec = json.load(open(a.spec))
    pages = spec["pages"] if "pages" in spec else [spec]
    warnings, cvs = [], []
    try:
        for i, p in enumerate(pages, 1):
            for k in ("footer", "page", "grid"):
                if k in spec and k not in p and "pages" in spec:
                    p[k] = spec[k]
            cvs.append(build_page(p, i, icons, warnings, prods))
    except KeyError as ex:
        sys.exit(f"ERROR: {ex.args[0]}")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    path = a.out + ".drawio"
    with open(path, "w", encoding="utf8") as f:
        f.write('<mxfile host="drawio" agent="databricks-architecture-skill">' + "".join(c.xml() for c in cvs) + "</mxfile>")
    print(f"wrote {path} ({len(cvs)} page(s))", flush=True)
    for w in warnings:
        print("LAYOUT:", w, flush=True)
    if a.export:
        export(path, [x.strip() for x in a.export.split(",") if x.strip()], a.scale, len(cvs))
    if not a.no_lint:
        lint = os.path.join(HERE, "drawio_lint.py")
        subprocess.run([sys.executable, "-I", lint, path, "--min-font", "12"])


main()
