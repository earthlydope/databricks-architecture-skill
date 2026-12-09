#!/usr/bin/env python3
"""Print today's date and time (local and UTC) to use as the as-of date on registers, reviews and diagram footers.

Why: model knowledge has a cut-off. Service status must be checked against today's date, never remembered.
Usage: python3 asof.py [--footer]"""
import argparse, datetime

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--footer", action="store_true", help="print a ready-to-paste footer line only")
a = ap.parse_args()
now = datetime.datetime.now().astimezone()
utc = now.astimezone(datetime.timezone.utc)
if a.footer:
    print(f"As of {now:%d %B %Y}".replace(" 0", " "))
else:
    print(f"As-of date : {now:%Y-%m-%d} ({now:%A %d %B %Y})")
    print(f"Local time : {now:%H:%M %Z} (UTC{now:%z})")
    print(f"UTC        : {utc:%Y-%m-%d %H:%M}")
    print(f"ISO week   : {now.isocalendar()[0]}-W{now.isocalendar()[1]:02d}")
    print("Use this date as the as-of date. Re-check any service status recorded more than 30 days before it.")
