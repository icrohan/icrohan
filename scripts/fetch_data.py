"""Fetch the public data the README cards are drawn from and write data/github.json.

Reads two public pages, no token needed:
  - https://github.com/users/<user>/contributions   (the contribution calendar, last ~year)
  - https://api.github.com/users/<user>/repos       (public repos: name, stars, language, pushed date)

Standard library only, so the GitHub Action needs no pip install.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

USER = os.environ.get("GH_USER", "icrohan")
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "github.json"
UA = {"User-Agent": "profile-readme-cards", "Accept": "text/html,application/json"}


def get(url: str, extra: dict | None = None) -> str:
    req = urllib.request.Request(url, headers={**UA, **(extra or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def contributions() -> list[dict]:
    html = get(f"https://github.com/users/{USER}/contributions")
    dates = dict(re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"\s+id="([^"]+)"', html))
    by_id = {v: k for k, v in dates.items()}
    days = {}
    for target, text in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        if target not in by_id:
            continue
        m = re.match(r"\s*(No|\d[\d,]*) contributions?", text)
        if m:
            days[by_id[target]] = 0 if m.group(1) == "No" else int(m.group(1).replace(",", ""))
    if len(days) < 300:
        raise SystemExit(f"parsed only {len(days)} days from the contribution calendar; GitHub's markup may have changed")
    return [{"date": d, "count": days[d]} for d in sorted(days)]


def repos() -> list[dict]:
    headers = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):  # optional: a higher rate limit inside the Action
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    data = json.loads(get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner&sort=pushed", headers))
    return [{"name": r["name"], "stars": r["stargazers_count"], "language": r["language"], "pushed": r["pushed_at"][:10],
             "description": r["description"] or "", "fork": r["fork"]} for r in data]


def main() -> None:
    out = {"user": USER, "fetched_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
           "contributions": contributions(), "repos": repos()}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    total = sum(d["count"] for d in out["contributions"])
    print(f"{len(out['contributions'])} days, {total} contributions, {len(out['repos'])} repos -> {OUT.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":
    main()
