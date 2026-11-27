#!/usr/bin/env python3
"""Check source and built app identities, including every embedded component."""
from pathlib import Path
import plistlib
import re
import argparse

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--derived-data", type=Path, default=root / "build")
parser.add_argument("--configuration", default="Release")
parser.add_argument("--source-root", type=Path, default=root / "source")
parser.add_argument("--without-extension", action="store_true")
args = parser.parse_args()
derived = args.derived_data.resolve()
source_root = args.source_root.resolve()
namespace = "se.karleklund.dayprivileges"
app = derived / f"Build/Products/{args.configuration}/DayPrivileges.app"
assert app.is_dir(), "Build the DayPrivileges Release scheme first"
constants = (source_root / "Shared/Constants.h").read_text()
team = re.search(r'kMTAppGroupIdentifier\s+@"([A-Z0-9]{10})\.' + re.escape(namespace), constants).group(1)

for directory in (root / "source", root / "application_management"):
    for path in directory.rglob("*"):
        if not path.is_file():
            continue
        try:
            text = path.read_text()
        except UnicodeDecodeError:
            continue
        for old in ("corp.sap", "7R5ZEU67FQ", "/Applications/Privileges.app"):
            assert old not in text, f"Upstream identity {old} remains in {path}"

count = 0
for path in app.rglob("Info.plist"):
    # Compiled storyboards also have Info.plist files without bundle metadata.
    with path.open("rb") as stream:
        info = plistlib.load(stream)
    identifier = info.get("CFBundleIdentifier")
    if identifier is None:
        continue
    assert identifier == namespace or identifier.startswith(namespace + "."), (path, identifier)
    executable = info.get("CFBundleExecutable")
    if executable:
        assert (path.parent / "MacOS" / executable).is_file(), (path, executable)
    count += 1
expected_count = 4 if args.without_extension else 5
assert count >= expected_count, f"Expected at least {expected_count} component bundles; found {count}"
if args.without_extension:
    assert not list(app.rglob("*.systemextension"))

for kind, suffixes in (("LaunchAgents", ("agent",)), ("LaunchDaemons", ("daemon", "helper", "watcher"))):
    for suffix in suffixes:
        path = app / "Contents/Library" / kind / f"{namespace}.{suffix}.plist"
        with path.open("rb") as stream:
            service = plistlib.load(stream)
        assert service["Label"] == f"{namespace}.{suffix}", path
        assert service["AssociatedBundleIdentifiers"] == namespace, path
        assert service["SpawnConstraint"]["team-identifier"] == team, path
        assert service["SpawnConstraint"]["signing-identifier"] == service["Label"], path
        program = service["Program"]
        assert program.startswith("/Applications/DayPrivileges.app/"), path
        installed_relative = program.removeprefix("/Applications/DayPrivileges.app/")
        assert (app / installed_relative).is_file(), program
        assert all(name.startswith(namespace + ".") for name in service.get("MachServices", {})), path

for source in ("DayPrivileges", "DayPrivilegesAgent", "DayPrivilegesCLI"):
    path = source_root / source / f"{source}.entitlements"
    with path.open("rb") as stream:
        entitlements = plistlib.load(stream)
    assert entitlements["com.apple.security.application-groups"] == [f"$(TeamIdentifierPrefix){namespace}"], path

processed = derived / f"Build/Intermediates.noindex/DayPrivileges.build/{args.configuration}"
for target, suffix in (("DayPrivilegesCLI", "cli"), ("DayPrivilegesDaemon", "daemon"), ("DayPrivilegesWatcher", "watcher")):
    found = list((processed / f"{target}.build/Objects-normal").glob("*/Processed-Info.plist"))
    assert found, target
    for path in found:
        with path.open("rb") as stream:
            info = plistlib.load(stream)
        assert info["CFBundleIdentifier"] == f"{namespace}.{suffix}", path
        assert info["CFBundleName"] == target, path

uninstaller = (root / "application_management/DayPrivileges2_Uninstall.sh").read_text()
assert 'pkgutil --forget "se.karleklund.dayprivileges.pkg"' in uninstaller
assert "dseditgroup" not in uninstaller, "Uninstalling must not grant account privileges"
print(f"PASS: {count} app/component identities, four launch services, settings groups, embedded executable metadata, and isolated uninstall paths")
