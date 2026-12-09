"""Shared helpers: read text from .docx/.md/.txt/.drawio, decode draw.io pages, match catalogue services."""
import base64, html, json, os, re, urllib.parse, zipfile, zlib
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))


def load_catalogue():
    with open(os.path.join(HERE, "catalogue.json"), encoding="utf8") as f:
        return json.load(f)["services"]


def strip_html(s):
    s = re.sub(r"<br\s*/?>", "\n", s or "", flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    return re.sub(r"[ \t\r\f\v]+", " ", s).strip()


def _decode_diagram(d):
    """A <diagram> holds either an <mxGraphModel> child or compressed text (base64 + raw deflate + URL encoding)."""
    child = d.find("mxGraphModel")
    if child is not None:
        return child
    txt = (d.text or "").strip()
    if not txt:
        return None
    try:
        raw = zlib.decompress(base64.b64decode(txt), -15).decode("utf8")
        return ET.fromstring(urllib.parse.unquote(raw))
    except Exception:
        try:
            return ET.fromstring(txt)
        except Exception:
            return None


def drawio_pages(path):
    """Yield (page_name, list_of_cells). Each cell: dict(id, label, style, vertex, edge, parent, x, y, w, h)."""
    root = ET.parse(path).getroot()
    diagrams = root.findall("diagram") if root.tag == "mxfile" else []
    if root.tag == "mxGraphModel":
        diagrams = [None]
    for d in diagrams:
        model = root if d is None else _decode_diagram(d)
        name = "page" if d is None else d.get("name", "page")
        cells = []
        if model is None:
            yield name, cells
            continue
        for el in model.iter():
            if el.tag not in ("mxCell", "object", "UserObject"):
                continue
            if el.tag == "mxCell":
                parent_obj = None
                cell = el
                label = el.get("value", "")
            else:
                parent_obj = el
                cell = el.find("mxCell")
                if cell is None:
                    continue
                label = el.get("label", "")
            if el.tag == "mxCell" and el in _object_children(model):
                continue
            geo = cell.find("mxGeometry")
            g = lambda k: float(geo.get(k, 0)) if geo is not None and geo.get(k) else 0.0
            cells.append(dict(
                id=(parent_obj if parent_obj is not None else cell).get("id", ""),
                label=strip_html(label), style=cell.get("style", "") or "",
                vertex=cell.get("vertex") == "1", edge=cell.get("edge") == "1",
                parent=cell.get("parent", ""), x=g("x"), y=g("y"), w=g("width"), h=g("height")))
        yield name, cells


_obj_cache = {}


def _object_children(model):
    key = id(model)
    if key not in _obj_cache:
        s = set()
        for el in model.iter():
            if el.tag in ("object", "UserObject"):
                c = el.find("mxCell")
                if c is not None:
                    s.add(c)
        _obj_cache[key] = s
    return _obj_cache[key]


def read_text(path):
    """Plain text from .docx, .drawio, .md, .txt, .csv, .html."""
    p = path.lower()
    if p.endswith(".docx"):
        with zipfile.ZipFile(path) as z:
            xml = z.read("word/document.xml").decode("utf8", "ignore")
        paras = re.findall(r"<w:p[ >].*?</w:p>", xml, re.S)
        return "\n".join(html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", q))) for q in paras)
    if p.endswith(".drawio") or p.endswith(".xml"):
        return "\n".join(c["label"] for _, cells in drawio_pages(path) for c in cells if c["label"])
    with open(path, encoding="utf8", errors="ignore") as f:
        t = f.read()
    return strip_html(t) if p.endswith((".html", ".htm")) else t


def _rx(term):
    return re.compile(r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])", re.I)


def find_services(text, labels=None, catalogue=None):
    """Return {canonical: {"hits": n, "old_names": [..]}} for services in text; labels (exact strings) also match label aliases."""
    catalogue = catalogue or load_catalogue()
    found = {}
    lab_set = {l.strip().lower() for l in (labels or []) if l}
    for s in catalogue:
        n = 0
        for term in [s["name"]] + s["aliases"]:
            n += len(_rx(term).findall(text))
        for term in s.get("label_aliases", []):
            n += sum(1 for l in lab_set if l == term.lower())
        olds = [o for o in s.get("old_names", []) if _rx(o).search(text)]
        if n or olds:
            found[s["name"]] = {"hits": n, "old_names": olds, "category": s["category"]}
    # drop parents that only matched through a more specific child (e.g. 'Fabric' inside 'Fabric App')
    return found
