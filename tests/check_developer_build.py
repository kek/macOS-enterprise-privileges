#!/usr/bin/env python3
"""Verify real development signatures and the absence of Endpoint Security."""
import argparse
from pathlib import Path
import plistlib
import re
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("app", type=Path)
parser.add_argument("--team")
args = parser.parse_args()
app = args.app.resolve()
namespace = "se.karleklund.dayprivileges"
info = plistlib.loads((app / "Contents/Info.plist").read_bytes())
assert info["CFBundleIdentifier"] == namespace
assert info["DayPrivilegesBuildFlavor"] == "Developer"
assert info["DayPrivilegesHasEndpointSecurity"] is False
assert not list(app.rglob("*.systemextension")), "Extension must not be bundled"
subprocess.run(["/usr/bin/codesign", "--verify", "--deep", "--strict", str(app)], check=True)


def signing(path):
    result = subprocess.run(["/usr/bin/codesign", "-d", "--verbose=4", str(path)],
                            capture_output=True, text=True, check=True)
    text = result.stderr + result.stdout
    team = re.search(r"^TeamIdentifier=(.+)$", text, re.M).group(1)
    identifier = re.search(r"^Identifier=(.+)$", text, re.M).group(1)
    authority = re.search(r"^Authority=(Apple Development:.+)$", text, re.M)
    assert authority, f"Expected an Apple Development certificate: {path}"
    result = subprocess.run(["/usr/bin/codesign", "-d", "--entitlements", ":-", str(path)],
                            capture_output=True, check=True)
    entitlements = plistlib.loads(result.stdout) if result.stdout.strip() else {}
    assert "com.apple.developer.endpoint-security.client" not in entitlements, path
    assert "com.apple.developer.system-extension.install" not in entitlements, path
    return team, identifier, authority.group(1), entitlements


team, identifier, authority, entitlements = signing(app)
assert identifier == namespace
assert team not in ("not set", "YOURTEAMID")
if args.team:
    assert team == args.team
group = f"{team}.{namespace}"
assert entitlements["com.apple.security.application-groups"] == [group]
expected = {
    "DayPrivilegesCLI": "cli", "DayPrivilegesDaemon": "daemon", "DayPrivilegesWatcher": "watcher",
    "DayPrivilegesAgent.app": "agent", "DayPrivilegesHelper.app": "helper",
}
for name, suffix in expected.items():
    path = app / "Contents/MacOS" / name
    component_team, component_id, component_authority, entitlements = signing(path)
    assert (component_team, component_id, component_authority) == (team, f"{namespace}.{suffix}", authority), path
    if suffix in ("cli", "agent"):
        assert entitlements["com.apple.security.application-groups"] == [group], path
signing(app / "Contents/XPCServices/DayPrivilegesXPC.xpc")

for path in (app / "Contents/Library").rglob("*.plist"):
    service = plistlib.loads(path.read_bytes())
    assert service["SpawnConstraint"]["team-identifier"] == team, path
    assert service["Label"].startswith(namespace + "."), path

# Read-only CLI calls: do not start the agent, install services, or grant rights.
cli = app / "Contents/MacOS/DayPrivilegesCLI"
for arguments, expected_status in ((["--version"], 0), (["--extension", "status"], 0), (["--extension", "on"], 6)):
    result = subprocess.run([str(cli), *arguments], capture_output=True, text=True, timeout=15)
    assert result.returncode == expected_status, (arguments, result.returncode, result.stdout, result.stderr)
    if "--extension" in arguments:
        assert "not included" in result.stdout + result.stderr
print(f"PASS: developer signatures for app and helpers ({team}), shared settings, launch constraints, no restricted entitlements or extension, and read-only CLI startup")
