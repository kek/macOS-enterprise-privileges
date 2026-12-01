# DayPrivileges

DayPrivileges is a personal fork of SAP Privileges 2.6.0. It defaults to a nine-hour timeout and a menu bar icon, with no Dock icon even while its dialog is open. The timeout and menu bar preference remain editable in Settings. Authentication is required by default because the original app's managed authentication policy does not apply to the independent fork.

## Artwork

DayPrivileges uses a custom sun-and-clock app icon and matching monochrome menu bar symbols. See [artwork/README.md](artwork/README.md) for editable vector sources, state meanings, and regeneration instructions.

## Independent identity

| Component | DayPrivileges identity |
|---|---|
| Installed app | `/Applications/DayPrivileges.app` |
| App and settings domain | `se.karleklund.dayprivileges` |
| Agent settings | `se.karleklund.dayprivileges.agent` |
| Shared app group | `<TEAMID>.se.karleklund.dayprivileges` |
| CLI | `DayPrivilegesCLI` |
| Installer receipt | `se.karleklund.dayprivileges.pkg` |
| Launch services | `se.karleklund.dayprivileges.agent`, `.daemon`, `.helper`, `.watcher` |
| System extension | `se.karleklund.dayprivileges.extension` |
| XPC services and distributed notifications | `se.karleklund.dayprivileges.*` |
| Support files and policy | `/Library/Application Support/DayPrivileges/` |
| PATH entry | `/private/etc/paths.d/DayPrivilegesCLI` |

Management templates, uninstall paths, notification actions, authorization rights, code-signing allowlists, and extension protection paths use the fork namespace. The original `corp.sap.privileges` preferences and timers are not imported. Existing upstream settings will not configure DayPrivileges; its own configuration domain can still be managed independently.

Both applications ultimately change membership in the same macOS `admin` group. They can coexist on disk, but simultaneous privilege sessions do not have independent administrator rights. A timer or policy in the original app can revoke rights during a DayPrivileges session. This fork does not disable, restart, or modify the original application or its management policy. Choose which app manages a user account's privilege sessions before relying on a nine-hour session.

## Build and test

Xcode 27 is required by this upstream project and its icon assets. From this repository:

```sh
bash scripts/build.sh
python3 tests/run.py
python3 tests/check_identity.py
```

The default build is unsigned and is for compilation and policy verification. Its app is at `build/Build/Products/Release/DayPrivileges.app`. Tests exercise the built production policy against in-memory settings and inspect the actual bundle identities and launch services. They do not install helpers or change account privileges.

## Terminal CLI

The installer adds `DayPrivilegesCLI` to the PATH for new terminal sessions. You
can also run `/Applications/DayPrivileges.app/Contents/MacOS/DayPrivilegesCLI`
directly. Use it as your normal logged-in account, without `sudo`:

```sh
DayPrivilegesCLI --add
DayPrivilegesCLI --add --reason 'Install development tools'
DayPrivilegesCLI --status
DayPrivilegesCLI --remove
DayPrivilegesCLI --help
```

Privilege requests use terminal prompts for your account password (hidden input),
any required reason, and usage policy acceptance. Type `yes` after reading the
policy to accept it. Repeating `--add` renews an existing session when renewal is
allowed. Authentication never opens a biometric or smart card dialog, even when
CLI biometrics are enabled in settings. A managed requirement for biometrics
returns exit code 1 instead of falling back to a password.

Without an interactive terminal, required password authentication fails with
exit code 1, missing reasons with 4, and unaccepted policies with 8. Supply
`--reason` for scripts; passwords are never accepted as arguments or piped input.
Reason and policy prompts stop safely on EOF. The CLI retains managed limits,
authentication requirements, and the agent's expiration timer.

CLI grants and renewals update the menu bar icon and countdown using the same
expiration deadline as `DayPrivilegesCLI --status`. Removing privileges clears
the countdown. The countdown is enabled by default and can be turned off in
Settings.

This supports terminal use within the logged-in user's macOS session. A signed
installation with its agent and privileged services is required; it does not
provide a standalone SSH-only daemon. Background menu bar indicators and
notifications may still appear, but privilege requests require no clicks. System
extension management (`--extension on/off`) is separate and may require macOS
approval outside the terminal.

## Signing

### Local developer build without Endpoint Security

To build a local developer version using an existing Apple Development identity:

```sh
python3 scripts/build-developer.py --team YOUR_ACTUAL_TEAM_ID \
  --identity 'Apple Development: Your Name (IDENTIFIER)'
```

This creates a separate `Developer` configuration in a generated source copy under `build/developer/Source`. It excludes the Endpoint Security target and its embedded bundle, removes the helper's system-extension-install entitlement, and disables extension activation in the app, helper, and CLI. It configures the signing team only in that generated copy. The extension-enabled release source remains available.

The resulting app is `build/developer/DerivedData/Build/Products/Developer/DayPrivileges.app`. The local installer is `build/developer/DayPrivileges-2.6.0-developer.pkg`. The application, CLI, and helpers use the Apple Development certificate; their signature checks and team launch constraints remain enabled. The installer wrapper is unsigned and intended for installation on this Mac, not public distribution.

To install that developer package:

```sh
sudo installer -pkg build/developer/DayPrivileges-2.6.0-developer.pkg -target /
```

The build command does not install or start launch services, request Endpoint Security privileges, or change the existing Privileges installation.

### Extension enabled distribution build

SAP's signing team has been replaced with the explicit `YOURTEAMID` placeholder. Configure your own signing team before making an installable build:

```sh
python3 scripts/configure-signing.py YOUR_ACTUAL_TEAM_ID
DAYPRIVILEGES_SIGNING_IDENTITY='Developer ID Application: Your Name (TEAMID)' \
  bash scripts/build.sh
```

The configuration command updates the project team, runtime app group, launch constraints, installer certificate allowlist, and uninstall app-group path together. The app-group entitlement uses Xcode's `TeamIdentifierPrefix`; it must match the configured signing team. See [Apple's macOS app group guidance](https://developer.apple.com/documentation/xcode/accessing-app-group-containers).

Privileged components must be signed by the same trusted authority. The bundled Endpoint Security extension also needs Apple's restricted entitlement and a corresponding provisioning profile; signing with an arbitrary certificate does not supply that entitlement. The system extension remains opt-in, following upstream behavior. Identity and helper signature checks have been preserved. An unsigned or ad-hoc-signed build is not an installable privilege manager.

## Package

For an installer built from a properly signed app:

```sh
python3 scripts/package.py \
  --installer-identity 'Developer ID Installer: Your Name (TEAMID)'
```

This creates `build/DayPrivileges-2.6.0.pkg`. Installer scripts register only the fork's services. They do not register or unload the original app's services. For distribution, notarize and staple the signed package using your own Apple credentials.

To inspect the payload during development without signing:

```sh
python3 scripts/package.py --allow-unsigned
```

The resulting `DayPrivileges-2.6.0-unsigned.pkg` is a build-validation artifact; do not install it as a working privilege manager. The package command creates artifacts only and never runs the installer.

## Upstream

Based on SAP/macOS-enterprise-privileges tag `2.6.0`, commit `f7e1538e918d8960180d64e59a9379dd017c55c6`. Upstream copyright and Apache 2.0 license notices are retained. The README below the fork introduction documents upstream features; it is not a separate DayPrivileges release feed.
