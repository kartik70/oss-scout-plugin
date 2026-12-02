#!/usr/bin/env python3
"""Repo-level memory for oss-scout.

seen.json remembers issues; this remembers repos, so the same popular repos
stop coming back every run. Three subcommands:

  lane                        print the discovery lane for this run
  exclude [--always A,B]      print JSON list of repos on cooldown today
  record                      read [{"repo": "o/r", "reported": N}, ...] on
                              stdin, update state, count one finished run

State lives in <home>/state/repos.json, where <home> is --home, else $OSS_SCOUT_HOME,
else ~/.oss-scout. Run with `python3 -I`.
"""
import argparse
import json
import os
import sys
from datetime import date, timedelta
from pathlib import Path

STATE = None  # set in main() once --home is known
LANES = ["trending", "issues", "midsize"]
# A repo that gave nothing usable rests longer than one that did.
COOLDOWN_DAYS = {"yielded": 7, "empty": 21}


def load():
    try:
        data = json.loads(STATE.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        data = {}
    data.setdefault("runs", 0)
    data.setdefault("repos", [])
    return data


def save(data):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n")
    tmp.replace(STATE)


def parse_day(text):
    return date.fromisoformat(text)


def cmd_lane(args):
    print(LANES[load()["runs"] % len(LANES)])


def cmd_exclude(args):
    today = parse_day(args.today) if args.today else date.today()
    always = {a.strip().lower() for a in (args.always or "").split(",") if a.strip()}
    out = []
    for r in load()["repos"]:
        name = r["repo"]
        if name.lower() in always or name.split("/")[0].lower() in always:
            continue
        days = COOLDOWN_DAYS.get(r.get("last_outcome"), COOLDOWN_DAYS["empty"])
        until = parse_day(r["last_scouted"]) + timedelta(days=days)
        if today < until:
            out.append({"repo": name, "until": until.isoformat()})
    out.sort(key=lambda x: x["repo"].lower())
    print(json.dumps(out))


def cmd_record(args):
    today = args.today or date.today().isoformat()
    parse_day(today)
    batch = json.load(sys.stdin)
    data = load()
    index = {r["repo"].lower(): r for r in data["repos"]}
    for item in batch:
        reported = int(item.get("reported", 0))
        row = index.get(item["repo"].lower())
        if row is None:
            row = {"repo": item["repo"], "issues_reported": 0}
            data["repos"].append(row)
            index[item["repo"].lower()] = row
        row["last_scouted"] = today
        row["last_outcome"] = "yielded" if reported > 0 else "empty"
        row["issues_reported"] = row.get("issues_reported", 0) + reported
    data["runs"] += 1
    save(data)
    print(json.dumps({"runs": data["runs"], "recorded": len(batch)}))


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--home", help="data directory (default $OSS_SCOUT_HOME or ~/.oss-scout)")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("lane").set_defaults(fn=cmd_lane)
    e = sub.add_parser("exclude")
    e.add_argument("--always", help="comma list of owner or owner/name never excluded")
    e.add_argument("--today", help="YYYY-MM-DD, for testing")
    e.set_defaults(fn=cmd_exclude)
    r = sub.add_parser("record")
    r.add_argument("--today", help="YYYY-MM-DD, for testing")
    r.set_defaults(fn=cmd_record)
    args = p.parse_args()
    global STATE
    home = Path(args.home or os.environ.get("OSS_SCOUT_HOME") or Path.home() / ".oss-scout")
    STATE = home.expanduser() / "state" / "repos.json"
    args.fn(args)


if __name__ == "__main__":
    main()
