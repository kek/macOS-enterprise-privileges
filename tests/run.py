#!/usr/bin/env python3
"""Run policy checks against the Release build's actual CLI object files."""
import os
from pathlib import Path
import platform
import plistlib
import subprocess
import argparse

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--derived-data", type=Path, default=root / "build")
parser.add_argument("--configuration", default="Release")
parser.add_argument("--source-root", type=Path, default=root / "source")
args = parser.parse_args()
derived = args.derived_data.resolve()
source_root = args.source_root.resolve()
os.chdir(root)
env = dict(os.environ)
env.setdefault("DEVELOPER_DIR", "/Applications/Xcode.app/Contents/Developer")
objects = derived / f"Build/Intermediates.noindex/DayPrivileges.build/{args.configuration}/DayPrivilegesCLI.build/Objects-normal" / platform.machine()
inputs = sorted(p for p in objects.glob("*.o") if p.name != "main.o")
if not inputs:
    raise SystemExit("Build the Release DayPrivileges scheme first; see FORK.md.")
cmd = ["/usr/bin/xcrun", "clang", "-fobjc-arc"]
if args.configuration == "Developer":
    cmd += ["-DDAYPRIVILEGES_HAS_ENDPOINT_SECURITY=0"]
for directory in sorted({p.parent for p in source_root.rglob("*.h")}):
    cmd += ["-I", str(directory)]
cmd += ["tests/ForkPolicyTests.m", *map(str, inputs)]
for framework in ("Cocoa", "Security", "OpenDirectory", "LocalAuthentication", "ServiceManagement", "SystemExtensions", "SystemConfiguration", "DiskArbitration"):
    cmd += ["-framework", framework]
test_executable = derived / "ForkPolicyTests"
cmd += ["-o", str(test_executable)]
subprocess.run(cmd, env=env, check=True)
subprocess.run([str(test_executable)], check=True)

# Link the actual CLI flow to in-memory test doubles, then drive its prompts
# through a separate pseudo-terminal. These checks cannot change real privileges.
terminal_executable = derived / "TerminalCLITests"
terminal_cmd = ["tests/TerminalCLITests.m" if item == "tests/ForkPolicyTests.m" else
                str(terminal_executable) if item == str(test_executable) else item for item in cmd]
subprocess.run(terminal_cmd, env=env, check=True)
subprocess.run(["python3", "tests/check_terminal_cli.py", str(terminal_executable)], check=True)

for name in ("Release-Info.plist", "Beta-Info.plist"):
    with (source_root / "DayPrivileges" / name).open("rb") as stream:
        info = plistlib.load(stream)
    assert info.get("LSUIElement") is True, name
    assert "NSDockTilePlugIn" not in info, name
with (derived / f"Build/Products/{args.configuration}/DayPrivileges.app/Contents/Info.plist").open("rb") as stream:
    info = plistlib.load(stream)
assert info.get("LSUIElement") is True
assert "NSDockTilePlugIn" not in info
print("PASS: Release/Beta sources and built app use menu bar / accessory mode")
