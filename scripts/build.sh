#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export DEVELOPER_DIR="${DEVELOPER_DIR:-/Applications/Xcode.app/Contents/Developer}"
signing=(CODE_SIGNING_ALLOWED=NO)
if [[ -n "${DAYPRIVILEGES_SIGNING_IDENTITY:-}" ]]; then
    if /usr/bin/grep -q YOURTEAMID source/Shared/Constants.h; then
        echo 'Run python3 scripts/configure-signing.py YOUR_ACTUAL_TEAM_ID first.' >&2
        exit 1
    fi
    signing=(CODE_SIGNING_ALLOWED=YES "CODE_SIGN_IDENTITY=$DAYPRIVILEGES_SIGNING_IDENTITY")
fi
/usr/bin/xcodebuild -project source/DayPrivileges.xcodeproj \
    -scheme DayPrivileges -configuration Release -derivedDataPath build \
    "${signing[@]}" build
