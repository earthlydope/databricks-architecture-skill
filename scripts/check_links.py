#!/usr/bin/env python3
"""Check that every URL written in the skill's Markdown files still resolves.

  python3 check_links.py [--files SKILL.md references/*.md README.md] [--timeout 25]

Reports non-200 answers and AWS documentation pages that answer 200 but show the 'Looking for Something?' not-found page.
Why: AWS moves documentation pages; a dead link in a register or a reference file is a quiet error."""
import argparse, glob, os, re, sys, urllib.request

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--files", nargs="*")
ap.add_argument("--timeout", type=int, default=25)
a = ap.parse_args()
files = a.files or [os.path.join(ROOT, "SKILL.md"), os.path.join(ROOT, "README.md")] + sorted(glob.glob(os.path.join(ROOT, "references", "*.md")))
urls = {}
for f in files:
    if not os.path.exists(f):
        continue
    for u in re.findall(r"https?://[^\s)>\]`|\"']+", open(f, encoding="utf8").read()):
        u = u.rstrip(".,;:")
        if "..." in u or "{" in u or "<" in u:
            continue
        urls.setdefault(u, os.path.basename(f))
bad = 0
for u, f in sorted(urls.items()):
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (link check)"})
        with urllib.request.urlopen(req, timeout=a.timeout) as r:
            code = r.status
            body = r.read(60000).decode("utf8", "ignore") if "docs.aws.amazon.com" in u else ""
        if "Looking for Something?" in body:
            code = "not-found page"
    except Exception as e:
        code = getattr(e, "code", str(e)[:40])
    if code != 200:
        bad += 1
        print(f"{code}  {u}   ({f})")
print(f"{len(urls)} URLs checked, {bad} problem(s)")
sys.exit(1 if bad else 0)
