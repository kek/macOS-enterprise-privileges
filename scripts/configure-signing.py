#!/usr/bin/env python3
"""Set this fork's Apple signing team without weakening helper validation."""
import argparse
from pathlib import Path
import re

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("team", help="Your ten-character Apple Developer team ID")
parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1],
                    help="Source tree to configure (defaults to this repository)")
args = parser.parse_args()
if not re.fullmatch(r"[A-Z0-9]{10}", args.team) or args.team == "YOURTEAMID":
    parser.error("Supply an actual ten-character Apple Developer team ID")
root = args.root.resolve()
constants = (root / "source/Shared/Constants.h").read_text()
current = re.search(r'kMTAppGroupIdentifier\s+@"([A-Z0-9]{10})\.se\.karleklund\.dayprivileges"', constants)
if not current:
    raise SystemExit("Cannot find the current team in Constants.h; no files changed")
old = current.group(1)
changed = 0
for directory in (root / "source", root / "application_management"):
    for path in directory.rglob("*"):
        if not path.is_file():
            continue
        try:
            text = path.read_text()
        except UnicodeDecodeError:
            continue
        if old in text:
            path.write_text(text.replace(old, args.team))
            changed += 1
print(f"Configured team {args.team} in {changed} files. Rebuild before signing or packaging.")
