#!/usr/bin/env python3
"""Look up a Databricks product or feature in Databricks's own release notes and report status wording with dates.

  python3 dbx_lookup.py "AI Search"
  python3 dbx_lookup.py "Lakebase" --since 2026-06-01 --limit 10
  python3 dbx_lookup.py "serverless" --cloud gcp          # read the GCP documentation feed instead of AWS
  python3 dbx_lookup.py --url https://docs.databricks.com/aws/en/oltp/projects/index.md

What it reads: the Databricks documentation release-notes feed (https://docs.databricks.com/<cloud>/en/feed.xml: about 1,800 items from
January 2025 to the read date), then the rename table (dbx_names.py). For each matching item it prints the date, title, link and the
sentences that say 'generally available', 'Public Preview', 'Beta', 'legacy', 'deprecated', 'retired', 'renamed' or 'now available in'.
It does not decide status: read the item, open the documentation page and the 'Features with limited regional availability' page, and
record status, URL and today's date in the service register. No item = Unknown, not GA. Status is per feature, per cloud and per region.
Databricks release types: Private Preview, Beta, Public Preview, GA (https://docs.databricks.com/aws/en/release-notes/release-types.md);
retirement phases: Legacy, Deprecated, End of Support, End of Life (https://docs.databricks.com/aws/en/release-notes/runtime/databricks-runtime-ver.md)."""
import argparse, datetime, email.utils, html, json, os, re, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0 (architecture status lookup)"}
PAT = re.compile(r"[^.]{0,200}\b(generally available|general availability|\bGA\b|Public Preview|Private Preview|Beta|Experimental|legacy|deprecat\w*|"
                 r"retire[sd]?|retirement|end of (support|life)|renamed|formerly|now called|is now|now available in|no longer)\b[^.]{0,220}\.", re.I)


def get(url, timeout=90):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return r.read().decode("utf8", "ignore")


def strip(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def feed(cloud):
    s = get(f"https://docs.databricks.com/{cloud}/en/feed.xml")
    out = []
    for it in re.findall(r"<item>(.*?)</item>", s, re.S):
        g = lambda tag: (re.search(rf"<{tag}>(.*?)</{tag}>", it, re.S) or [None, ""])[1]
        title = strip(re.sub(r"<!\[CDATA\[|\]\]>", "", g("title")))
        body = strip(re.sub(r"<!\[CDATA\[|\]\]>", "", g("description")))
        d = g("pubDate")
        try:
            date = email.utils.parsedate_to_datetime(d).date().isoformat()
        except Exception:
            date = ""
        out.append({"date": date, "title": title, "url": g("link"), "body": body, "category": strip(g("category"))})
    return out


def inspect(url, maxhits):
    s = get(url)
    body = strip(re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S))
    hits, seen = [], set()
    for m in PAT.finditer(body):
        t = m.group(0).strip()
        if t.lower()[:100] not in seen:
            seen.add(t.lower()[:100]); hits.append(t)
        if len(hits) >= maxhits:
            break
    title = re.search(r"title: (.*)", s) or re.search(r"<title>([^<]+)", s)
    return {"url": url, "title": strip(title.group(1)) if title else "", "status_sentences": hits}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("query", nargs="?")
    ap.add_argument("--url", action="append")
    ap.add_argument("--cloud", default="aws", choices=["aws", "gcp"], help="documentation feed to read (Azure Databricks documents on learn.microsoft.com)")
    ap.add_argument("--since")
    ap.add_argument("--limit", type=int, default=12)
    ap.add_argument("--hits", type=int, default=3)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.query and not a.url:
        ap.error("give a query or --url")
    out = {"checked_on": datetime.date.today().isoformat(), "query": a.query, "cloud": a.cloud, "items": [], "pages": []}
    if a.query:
        words = [w for w in re.findall(r"[a-z0-9+]+", a.query.lower())]
        try:
            items = feed(a.cloud)
        except Exception as e:
            sys.exit(f"feed read failed: {e}")
        phrase = a.query.lower().strip()
        exact = [it for it in items if phrase in (it["title"] + " " + it["body"]).lower()]
        pool = exact if exact else items  # a whole-phrase match wins; otherwise fall back to items that contain every word
        out["match"] = "phrase" if exact else "all words"
        for it in sorted(pool, key=lambda x: x["date"], reverse=True):
            hay = (it["title"] + " " + it["body"]).lower()
            if not all(w in hay for w in words):
                continue
            if a.since and it["date"] < a.since:
                continue
            it["status_sentences"] = [m.group(0).strip()[:380] for m in PAT.finditer(it["title"] + ". " + it["body"])][: a.hits]
            del it["body"]
            out["items"].append(it)
        out["feed_items"] = len(items)
        out["items"] = out["items"][: a.limit]
    for u in a.url or []:
        try:
            out["pages"].append(inspect(u, a.hits * 2))
        except Exception as e:
            out["pages"].append({"url": u, "error": str(e)})
    if a.json:
        print(json.dumps(out, indent=1)); return
    if a.query:
        print(f"Databricks release notes ({a.cloud}) for '{a.query}', {out['checked_on']}, newest first ({out.get('feed_items', 0)} feed items read):")
        for it in out["items"]:
            print(f"\n- {it['date']} | {it['title']}\n  {it['url']}")
            for s in it["status_sentences"]:
                print("  >", s)
        if not out["items"]:
            print("  (no matching item: status Unknown. Try other words, drop --since, or read the documentation page.)")
        print("\nRename table:", flush=True)
        subprocess.run([sys.executable, "-I", os.path.join(HERE, "dbx_names.py"), "status", a.query])
    for p in out["pages"]:
        print(f"\n== {p.get('title','')}\n   {p['url']}")
        if p.get("error"):
            print("   error:", p["error"])
        for t in p.get("status_sentences", []):
            print("   >", t[:400])
        if not p.get("error") and not p.get("status_sentences"):
            print("   (no preview / GA / legacy wording found on this page: not proof of GA; check the release notes and the regional availability page)")
    print("\nRecord: status, source URL, item date, cloud, region and today's date in the service register.")


main()
