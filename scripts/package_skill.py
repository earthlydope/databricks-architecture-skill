#!/usr/bin/env python3
"""Build the installable package from this folder.

  python3 package_skill.py [--out DIR]

Writes databricks-architecture.skill: a zip with a top-level databricks-architecture/ folder, the same layout as the sibling skills. It contains no icon files
(Databricks artwork is never bundled; cloud icons come from the sibling skills). .git, caches, .DS_Store, assets/icons/user and existing .skill files are left out."""
import argparse, os, zipfile

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--out", default=ROOT)
a = ap.parse_args()
path = os.path.join(a.out, "databricks-architecture.skill")
n = 0
with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
    for dp, dn, fs in os.walk(ROOT):
        dn[:] = sorted(d for d in dn if d not in {".git", "__pycache__"})
        for f in sorted(fs):
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, ROOT).replace(os.sep, "/")
            if f in (".DS_Store", ".gitignore") or f.endswith((".skill", ".pyc")):
                continue
            if rel.startswith("assets/icons/user/") and rel != "assets/icons/user/README.md":
                continue
            z.write(full, "databricks-architecture/" + rel)
            n += 1
print(f"{path}: {n} files, {os.path.getsize(path)/1e6:.1f} MB")
