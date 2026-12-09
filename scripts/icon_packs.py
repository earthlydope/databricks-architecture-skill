#!/usr/bin/env python3
"""Icon packs for the cloud side of Databricks diagrams. Databricks products themselves are plain tiles (see references/icons.md).

  python3 icon_packs.py check                      # which official cloud icon packs are installed next to this skill, release and source
  python3 icon_packs.py find "aws:Amazon S3"       # resolve a name to an icon file ("aws:", "azure:" or "user:")
  python3 icon_packs.py find "azure:Azure Databricks"

Packs are NOT bundled here. They are read from the sibling skills that already carry them, searched in the folder next to this skill and in
~/.claude/skills:  AWS Architecture / aws-architecture(-skill)  and  Azure Architecture / azure-architecture(-skill). Install the AWS icons with that
skill's fetch_icons.py (ask the person first). "user:" reads assets/icons/user/map.json, a folder you fill yourself (for example with Databricks
artwork you have written permission to use; this skill never downloads Databricks artwork).
Why: AWS and Microsoft permit their icons in architecture diagrams; Databricks publishes no diagram icon set and its brand terms require an approved
permission request for any use of its logos or artwork."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
USER = os.path.join(ROOT, "assets", "icons", "user")
NAMES = {"aws": ["AWS Architecture", "aws-architecture", "aws-architecture-skill"],
         "azure": ["Azure Architecture", "azure-architecture", "azure-architecture-skill"]}


def search_dirs():
    return [os.path.normpath(os.path.join(ROOT, "..")), os.path.expanduser("~/.claude/skills")]


def find_pack_root(pack):
    for base in search_dirs():
        for n in NAMES[pack]:
            p = os.path.join(base, n)
            if os.path.isdir(os.path.join(p, "assets", "icons")):
                return p
    return None


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


class Pack:
    def __init__(self, name):
        self.name, self.root = name, find_pack_root(name)
        self.entries, self.release, self.source = [], "", ""
        if not self.root:
            return
        icons = os.path.join(self.root, "assets", "icons")
        man = {}
        try:
            man = json.load(open(os.path.join(icons, "manifest.json")))["packs"][name]
        except Exception:
            pass
        self.release = man.get("release_date") or man.get("version", "")
        self.source = man.get("page", "")
        if name == "aws":
            try:
                idx = json.load(open(os.path.join(icons, "index.json")))
                for e in idx["entries"]:
                    if e["kind"] in ("service", "resource") and e.get("variant") in (None, "light"):
                        nm = e["name"] if e["kind"] == "service" else f"{e['service']} {e['name']}"
                        self.entries.append({"name": nm, "key": e["key"], "file": os.path.join(icons, e["file"]), "kind": e["kind"]})
            except Exception:
                pass
            self.aliases = {}
            try:
                for s in json.load(open(os.path.join(self.root, "scripts", "catalogue.json")))["services"]:
                    for n in [s["name"]] + s["aliases"] + s["old_names"] + s["label_aliases"]:
                        if s.get("icon"):
                            self.aliases.setdefault(norm(n), s["icon"])
            except Exception:
                self.aliases = {}
        else:  # azure: no index file, so index the SVG names
            base = os.path.join(icons, man.get("path", "azure"))
            for dp, _, fs in os.walk(base):
                for f in fs:
                    m = re.match(r"\d+-icon-service-(.+)\.svg$", f)
                    if m:
                        self.entries.append({"name": m.group(1).replace("-", " "), "key": m.group(1), "file": os.path.join(dp, f), "kind": "service"})
            self.aliases = {}

    def resolve(self, q):
        n = norm(q)
        if self.name == "aws" and n in self.aliases:
            for e in self.entries:
                if e["key"] == self.aliases[n]:
                    return e
        for e in self.entries:
            if norm(e["name"]) == n or norm(e["key"]) == n:
                return e
        words = [w for w in re.findall(r"[a-z0-9]+", q.lower()) if w not in ("amazon", "aws", "azure", "microsoft")]
        hits = [e for e in self.entries if all(w in norm(e["name"] + e["key"]) for w in words)] if words else []
        hits.sort(key=lambda e: (e["kind"] != "service", len(e["name"])))
        if hits:
            return hits[0]
        raise KeyError(f"no {self.name} icon for '{q}'. Closest: " + "; ".join(e["name"] for e in self._near(words)[:5]))

    def _near(self, words):
        sc = sorted(self.entries, key=lambda e: -sum(w in norm(e["name"]) for w in words))
        return sc[:8]


class Packs:
    def __init__(self):
        self.packs = {n: Pack(n) for n in NAMES}
        self.user = {}
        try:
            self.user = json.load(open(os.path.join(USER, "map.json")))
        except Exception:
            pass
        self.used = set()

    def resolve(self, q):
        """q = 'aws:<name>' | 'azure:<name>' | 'user:<name>'. Returns {file, name, pack}."""
        if ":" not in q:
            raise KeyError(f"'{q}': prefix the pack (aws:, azure:, user:), or use a Databricks product name (plain tile)")
        pk, name = q.split(":", 1)
        pk = pk.strip().lower()
        if pk == "user":
            f = self.user.get(name)
            if not f:
                raise KeyError(f"user icon '{name}' is not in assets/icons/user/map.json")
            return {"file": os.path.join(USER, f), "name": name, "pack": "user"}
        p = self.packs.get(pk)
        if not p or not p.root:
            raise KeyError(f"the {pk} icon pack is not installed next to this skill (looked in {', '.join(search_dirs())}). Install the {pk} skill and its icons, or use \"tile\".")
        if not p.entries:
            raise KeyError(f"the {pk} skill is present but its icons are not installed: run its scripts/fetch_icons.py download --yes (ask the person first)")
        e = p.resolve(name.strip())
        self.used.add(pk)
        return {"file": e["file"], "name": e["name"], "pack": pk}

    def footer(self):
        out = []
        for k in sorted(self.used):
            p = self.packs[k]
            label = {"aws": "AWS Architecture Icons", "azure": "Azure Public Service Icons"}[k]
            out.append(f"{label} {p.release}".strip())
        return out


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    f = sub.add_parser("find"); f.add_argument("name")
    a = ap.parse_args()
    P = Packs()
    if a.cmd == "check":
        for k, p in P.packs.items():
            print(f"{k:6} " + (f"{p.root} | release {p.release or '?'} | {len(p.entries)} icons indexed | {p.source}" if p.root else "not found next to this skill"))
        print(f"user   {len(P.user)} icons mapped in assets/icons/user/map.json")
        print("Databricks products: plain tiles (no Databricks artwork is bundled or downloaded).")
    else:
        try:
            r = P.resolve(a.name)
            print(f"{r['pack']}: {r['name']}\n  {r['file']}")
        except KeyError as e:
            sys.exit(e.args[0])
