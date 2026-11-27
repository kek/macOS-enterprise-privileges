#!/bin/bash

# SAPCorp_Privileges2_Uninstall.sh, 0.2.7
# (c) 2016-2026, SAP SE (Marc Thielemann <marc.thielemann@sap.com>)

# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#  
# http://www.apache.org/licenses/LICENSE-2.0
#  
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# latest change:
# 2026/06/24


exitCode=0

# this script must be run with root privileges
if [[ "$(/usr/bin/id -u)" -eq 0 ]]; then
	
	# disable the system extension, but only if the installed DayPrivileges version supports this
	cliPath="/Applications/DayPrivileges.app/Contents/MacOS/DayPrivilegesCLI"
	
	if [[ -x "$cliPath" && -n $("$cliPath" 2>&1 >/dev/null | /usr/bin/grep -- "--extension") ]]; then
	
		"$cliPath" -e off >/dev/null 2>&1
	
		if [[ $? -ne 0 ]]; then
	
			echo "Failed to disable system extension"
			exitCode=2
		fi
	fi
	
	if [[ $exitCode -eq 0 ]]; then
	
		# redirect all output to /dev/null
		exec >/dev/null 2>&1
	
		currentUser=$(/bin/ls -l /dev/console | /usr/bin/awk '{ print $3 }')
		
		if [[ -n "$currentUser" && "$currentUser" != "root" ]]; then
		
			# unload the launch agent and quit all of our applications
			/bin/launchctl bootout gui/$(/usr/bin/id -u "$currentUser") /Library/LaunchAgents/se.karleklund.dayprivileges.agent.plist
			/bin/sleep 2 && /usr/bin/sudo -u "$currentUser" /usr/bin/killall "DayPrivileges" "DayPrivilegesAgent" "DayPrivilegesCLI"
				
			# delete user-specific files
			userHome=$(/usr/bin/dscl . -read "/Users/$currentUser" NFSHomeDirectory | /usr/bin/sed 's/^[^\/]*//g')
			
			if [[ -d "$userHome" && "$userHome" != "/var/empty" ]]; then
			
				/usr/bin/sudo -u "$currentUser" /usr/bin/defaults delete se.karleklund.dayprivileges
				/usr/bin/sudo -u "$currentUser" /usr/bin/defaults delete se.karleklund.dayprivileges.agent
				/usr/bin/sudo -u "$currentUser" /usr/bin/defaults delete se.karleklund.dayprivileges.docktileplugin
				
				/bin/rm -rf "${userHome}/Library/Preferences/se.karleklund.dayprivileges"* \
							"${userHome}/Library/Containers/se.karleklund.dayprivileges"* \
							"${userHome}/Library/Group Containers/YOURTEAMID.se.karleklund.dayprivileges" \
							"${userHome}/Library/Application Scripts/se.karleklund.dayprivileges"*
			fi
			
			# remove the Dock item	
			dockError=0
			itemsCount=0
			dockPlist="${userHome}/Library/Preferences/com.apple.dock.plist"
									
			while [[ "$dockError" -eq 0 ]]; do
										
				dockItem=$(/usr/bin/sudo -u "$currentUser" /usr/libexec/PlistBuddy -c "Print :persistent-apps:$itemsCount:tile-data:bundle-identifier" "$dockPlist")
	
				if [[ -n "$dockItem" ]]; then

					if [[ "$dockItem" = "se.karleklund.dayprivileges" ]]; then
		
						/usr/bin/sudo -u "$currentUser" /usr/libexec/PlistBuddy -c "Delete :persistent-apps:$itemsCount" "$dockPlist"
			
						# kill the cfprefsd and the Dock to make sure the changes take effect
						/usr/bin/sudo -u "$currentUser" /usr/bin/killall cfprefsd Dock
					
						break	
					else
						itemsCount=$(( $itemsCount+1 ))	
					fi
		
				else
					dockError=1
				fi
			done
		fi
		
		# unload the launchd plists
		plistPaths=( \
			"/Library/LaunchDaemons/se.karleklund.dayprivileges.daemon.plist" \
			"/Library/LaunchDaemons/se.karleklund.dayprivileges.watcher.plist" \
			"/Library/LaunchDaemons/se.karleklund.dayprivileges.helper.plist" \
		)
	
		for plistPath in "${plistPaths[@]}"; do
		
			if [[ -r "$plistPath" ]]; then
	
				/bin/launchctl bootout system "$plistPath"
			fi
		done
		
		# just for sure ...
		/bin/sleep 2 && /usr/bin/killall "se.karleklund.dayprivileges.helper" "DayPrivilegesDaemon" "DayPrivilegesWatcher" "DayPrivilegesHelper"
		
		# remove the global stuff
		/bin/rm -rf "/Library/LaunchDaemons/se.karleklund.dayprivileges"* \
					"/Library/LaunchAgents/se.karleklund.dayprivileges"* \
					"/Library/Application Support/DayPrivileges" \
					"/Applications/DayPrivileges.app" \
					"/private/etc/paths.d/DayPrivilegesCLI" \
					"/Library/Scripts/VoiceOver/DayPrivileges Time Left.scpt" \
					"/Library/Application Support/JAMF/Receipts/DayPrivileges_"*.pkg
		
		# remove the package receipt
		/usr/sbin/pkgutil --forget "se.karleklund.dayprivileges.pkg"
	fi

else
	echo "You must be root in order to run this script!"
	exitCode=1
fi

exit $exitCode
