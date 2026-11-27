#!/usr/bin/env python3
"""Build and package a certificate-signed local developer app without Endpoint Security."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import plistlib
import shutil
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--team", required=True, help="Apple Developer team ID")
parser.add_argument("--identity", required=True, help="Apple Development identity name or SHA-1")
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
work = root / "build/developer"
source_tree = work / "Source"
derived = work / "DerivedData"
if source_tree.exists():
    shutil.rmtree(source_tree)
source_tree.mkdir(parents=True)
shutil.copytree(root / "source", source_tree / "source",
                ignore=shutil.ignore_patterns("xcuserdata", "*.xcuserstate"))
subprocess.run(["/usr/bin/python3", str(root / "scripts/configure-signing.py"),
                args.team, "--root", str(source_tree)], check=True)

# Generate a Developer configuration in the disposable source copy. The main
# project and its extension-enabled Release configurations remain unchanged.
project = source_tree / "source/DayPrivileges.xcodeproj/project.pbxproj"
data = json.loads(subprocess.check_output(
    ["/usr/bin/plutil", "-convert", "json", "-o", "-", str(project)]))
objects = data["objects"]
extension_targets = {key for key, value in objects.items()
                     if value.get("isa") == "PBXNativeTarget" and value.get("name") == "DayPrivilegesExtension"}
extension_phases = {key for key, value in objects.items()
                    if value.get("isa") == "PBXCopyFilesBuildPhase" and value.get("name") == "Embed System Extension"}
extension_dependencies = {key for key, value in objects.items()
                          if value.get("isa") == "PBXTargetDependency" and value.get("target") in extension_targets}
for value in list(objects.values()):
    if value.get("isa") == "PBXProject":
        value["targets"] = [target for target in value["targets"] if target not in extension_targets]
    if value.get("isa") == "PBXNativeTarget":
        value["dependencies"] = [dep for dep in value.get("dependencies", []) if dep not in extension_dependencies]
        value["buildPhases"] = [phase for phase in value.get("buildPhases", []) if phase not in extension_phases]
    if value.get("isa") == "XCConfigurationList":
        release = next(key for key in value["buildConfigurations"] if objects[key]["name"] == "Release")
        developer = copy.deepcopy(objects[release])
        developer["name"] = "Developer"
        settings = developer["buildSettings"]
        for key in list(settings):
            if key.startswith("PROVISIONING_PROFILE"):
                del settings[key]
            elif key.startswith("CODE_SIGN_IDENTITY"):
                settings[key] = args.identity
            elif key.startswith("DEVELOPMENT_TEAM"):
                settings[key] = args.team
        settings.update(CODE_SIGN_STYLE="Manual", DEVELOPMENT_TEAM=args.team,
                        CODE_SIGN_IDENTITY=args.identity, REGISTER_APP_GROUPS="NO",
                        INFOPLIST_KEY_DayPrivilegesBuildFlavor="Developer")
        definitions = settings.get("GCC_PREPROCESSOR_DEFINITIONS", ["$(inherited)"])
        if isinstance(definitions, str):
            definitions = [definitions]
        settings["GCC_PREPROCESSOR_DEFINITIONS"] = [*definitions, "DAYPRIVILEGES_HAS_ENDPOINT_SECURITY=0"]
        if settings.get("CODE_SIGN_ENTITLEMENTS", "").startswith("DayPrivilegesHelper/"):
            settings["CODE_SIGN_ENTITLEMENTS"] = "DayPrivilegesHelper/DayPrivilegesHelper-Developer.entitlements"
            settings.pop("INFOPLIST_KEY_NSSystemExtensionUsageDescription", None)
        identifier = hashlib.sha256((release + "Developer").encode()).hexdigest()[:24].upper()
        objects[identifier] = developer
        value["buildConfigurations"].append(identifier)
with project.open("wb") as stream:
    plistlib.dump(data, stream, sort_keys=False)
entitlements = source_tree / "source/DayPrivilegesHelper/DayPrivilegesHelper-Developer.entitlements"
with entitlements.open("wb") as stream:
    plistlib.dump({}, stream)
for name in ("Release-Info.plist", "Beta-Info.plist"):
    path = source_tree / "source/DayPrivileges" / name
    info = plistlib.loads(path.read_bytes())
    info["DayPrivilegesBuildFlavor"] = "Developer"
    info["DayPrivilegesHasEndpointSecurity"] = False
    path.write_bytes(plistlib.dumps(info))

env = dict(os.environ)
env.setdefault("DEVELOPER_DIR", "/Applications/Xcode.app/Contents/Developer")
subprocess.run(["/usr/bin/xcodebuild", "-project", str(project.parent),
                "-scheme", "DayPrivileges", "-configuration", "Developer",
                "-derivedDataPath", str(derived), "CODE_SIGNING_ALLOWED=YES",
                "CODE_SIGN_IDENTITY=" + args.identity, "DEVELOPMENT_TEAM=" + args.team,
                "PROVISIONING_PROFILE_SPECIFIER=", "build"], env=env, check=True)
app = derived / "Build/Products/Developer/DayPrivileges.app"
subprocess.run(["/usr/bin/python3", str(root / "tests/check_developer_build.py"),
                str(app), "--team", args.team], check=True)
subprocess.run(["/usr/bin/python3", str(root / "scripts/package.py"), "--developer",
                "--app", str(app), "--output", str(work / "DayPrivileges-2.6.0-developer.pkg")], check=True)
print("Developer app:", app)
