#!/usr/bin/env python3
"""Package only DayPrivileges and its own launch services; never install it."""
import argparse
from pathlib import Path
import plistlib
import shutil
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--allow-unsigned", action="store_true", help="Create a clearly labeled build-validation package")
parser.add_argument("--installer-identity", help="Developer ID Installer identity, for a signed installer")
parser.add_argument("--developer", action="store_true", help="Package a verified developer-signed app for local installation")
parser.add_argument("--app", type=Path, help="App bundle to package")
parser.add_argument("--output", type=Path, help="Output package filename")
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
app = (args.app or root / "build/Build/Products/Release/DayPrivileges.app").resolve()
if not app.is_dir():
    parser.error("Build DayPrivileges first with bash scripts/build.sh")
with (app / "Contents/Info.plist").open("rb") as stream:
    info = plistlib.load(stream)
if info.get("CFBundleIdentifier") != "se.karleklund.dayprivileges":
    parser.error("Unexpected application bundle identifier")
if args.allow_unsigned and args.installer_identity:
    parser.error("Use either --allow-unsigned or --installer-identity")
if args.developer and (args.allow_unsigned or args.installer_identity):
    parser.error("--developer cannot be combined with --allow-unsigned or --installer-identity")
if args.developer:
    subprocess.run(["/usr/bin/python3", str(root / "tests/check_developer_build.py"), str(app)], check=True)
elif not args.allow_unsigned:
    if not args.installer_identity:
        parser.error("Supply --installer-identity, or --allow-unsigned for build validation")
    subprocess.run(["/usr/bin/codesign", "--verify", "--deep", "--strict", str(app)], check=True)
    if "YOURTEAMID" in (root / "source/Shared/Constants.h").read_text():
        parser.error("Configure the fork signing team before packaging for installation")

version = info["CFBundleShortVersionString"]
suffix = "-developer" if args.developer else "-unsigned" if args.allow_unsigned else ""
output = (args.output or root / "build" / f"DayPrivileges-{version}{suffix}.pkg").resolve()
with tempfile.TemporaryDirectory(prefix="dayprivileges-package-") as temporary:
    payload = Path(temporary) / "payload"
    destination = payload / "Applications/DayPrivileges.app"
    destination.parent.mkdir(parents=True)
    shutil.copytree(app, destination, symlinks=True)
    service_count = 0
    for kind in ("LaunchAgents", "LaunchDaemons"):
        target = payload / "Library" / kind
        target.mkdir(parents=True)
        for source in (app / "Contents/Library" / kind).glob("*.plist"):
            with source.open("rb") as stream:
                service = plistlib.load(stream)
            if not service["Label"].startswith("se.karleklund.dayprivileges."):
                parser.error(f"Unexpected service: {source}")
            program = service["Program"]
            prefix = "/Applications/DayPrivileges.app/"
            if not program.startswith(prefix) or not (app / program[len(prefix):]).is_file():
                parser.error(f"Missing or incorrectly named embedded service executable: {program}")
            shutil.copy2(source, target / source.name)
            service_count += 1
    if service_count != 4:
        parser.error(f"Expected four launch services, found {service_count}")
    pathdir = payload / "private/etc/paths.d"
    pathdir.mkdir(parents=True)
    (pathdir / "DayPrivilegesCLI").write_text("/Applications/DayPrivileges.app/Contents/MacOS\n")
    command = ["/usr/bin/pkgbuild", "--root", str(payload), "--identifier",
               "se.karleklund.dayprivileges.pkg", "--version", version,
               "--install-location", "/", "--ownership", "recommended",
               "--scripts", str(root / "scripts/installer")]
    if args.installer_identity:
        command += ["--sign", args.installer_identity]
    subprocess.run([*command, str(output)], check=True)
print(output)
if args.allow_unsigned:
    print("Build-validation artifact only. Privileged helpers require properly signed code.")
elif args.developer:
    print("Local developer installer: application and helpers are Apple Development-signed; installer wrapper is unsigned.")
