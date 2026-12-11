#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Score every sample: before vs after. Run from the repo root.

    python3 tools/score_samples.py
    python3 tools/score_samples.py --markdown
"""

import argparse
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import uslub  # noqa: E402


def parse(path):
    text = open(path, encoding="utf-8").read()
    title = text.splitlines()[0].lstrip("# ").strip()
    meta = {}
    for line in text.splitlines()[1:6]:
        m = re.match(r"^(\w+):\s*(.+)$", line)
        if m:
            meta[m.group(1)] = m.group(2).strip()
    before = re.search(r"## before\s*\n(.*?)\n## after", text, re.S)
    after = re.search(r"## after\s*\n(.*?)\n## why", text, re.S)
    if not before or not after:
        raise SystemExit("cannot parse %s" % path)
    return {"title": title, "meta": meta,
            "before": before.group(1).strip(), "after": after.group(1).strip()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--markdown", action="store_true")
    args = ap.parse_args()

    rows = []
    for path in sorted(glob.glob(os.path.join(ROOT, "samples", "*.md"))):
        s = parse(path)
        b = uslub.lint(s["before"])
        a = uslub.lint(s["after"])
        rows.append((os.path.basename(path), s["meta"].get("register", ""),
                     b["score"], a["score"], b["counts"]["error"], a["counts"]["error"],
                     s["title"]))

    if args.markdown:
        print("| # | Sample | Register | Before | After |")
        print("|---|---|---|---:|---:|")
        for name, reg, bs, as_, _be, _ae, title in rows:
            print("| %s | %s | %s | %d | **%d** |"
                  % (name[:2], title.split("·")[-1].strip(), reg, bs, as_))
    else:
        for name, reg, bs, as_, be, ae, title in rows:
            print("%-26s %-14s %3d -> %3d   errors %d -> %d"
                  % (name, reg, bs, as_, be, ae))

    if rows:
        print("\n%d samples · average %.1f -> %.1f"
              % (len(rows), sum(r[2] for r in rows) / len(rows),
                 sum(r[3] for r in rows) / len(rows)))
        worst = min(rows, key=lambda r: r[3])
        print("lowest after: %s (%d)" % (worst[0], worst[3]))


if __name__ == "__main__":
    main()
