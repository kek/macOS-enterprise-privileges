/*
    Constants.h
    Copyright 2016-2026 SAP SE
     
    Licensed under the Apache License, Version 2.0 (the "License");
    you may not use this file except in compliance with the License.
    You may obtain a copy of the License at
     
    http://www.apache.org/licenses/LICENSE-2.0
     
    Unless required by applicable law or agreed to in writing, software
    distributed under the License is distributed on an "AS IS" BASIS,
    WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
    See the License for the specific language governing permissions and
    limitations under the License.
*/

#ifndef DAYPRIVILEGES_HAS_ENDPOINT_SECURITY
#define DAYPRIVILEGES_HAS_ENDPOINT_SECURITY 1
#endif

#define kMTAppName                                  @"DayPrivileges"
#define kMTDaemonMachServiceName                    @"se.karleklund.dayprivileges.daemon.xpc"
#define kMTAgentMachServiceName                     @"se.karleklund.dayprivileges.agent.xpc"
#define kMTHelperMachServiceName                    @"se.karleklund.dayprivileges.helper.xpc"
#define kMTExtensionMachServiceName                 @"se.karleklund.dayprivileges.extension.xpc"
#define kMTXPCServiceName                           @"se.karleklund.dayprivileges.xpcservice"
#define kMTQueuedEventsPlistName                    @"QueuedEvents.plist"
#define kMTAppBundleIdentifier                      @"se.karleklund.dayprivileges"
#define kMTAgentBundleIdentifier                    @"se.karleklund.dayprivileges.agent"
#define kMTCLIBundleIdentifier                      @"se.karleklund.dayprivileges.cli"
#define kMTExtensionBundleIdentifier                @"se.karleklund.dayprivileges.extension"
#define kMTHelperBundleIdentifier                   @"se.karleklund.dayprivileges.helper"
#define kMTAuthRightName                            "se.karleklund.dayprivileges.auth"
#define kMTAppGroupIdentifier                       @"YOURTEAMID.se.karleklund.dayprivileges"
#define kMTDockTilePluginBundleIdentifier           @"se.karleklund.dayprivileges.docktileplugin"
#define kMTErrorDomain                              @"se.karleklund.dayprivileges.ErrorDomain"
#define kMTWebhookEventTypeGranted                  @"se.karleklund.dayprivileges.granted"
#define kMTWebhookEventTypeRevoked                  @"se.karleklund.dayprivileges.revoked"
#define kMTGitHubURL                                @"https://github.com/SAP/macOS-enterprise-privileges"
#define kMTDiskutilPath                             @"/usr/sbin/diskutil"
#define kMTspctlPath                                @"/usr/sbin/spctl"
#define kMTUsagePolicyFileBasePath                  @"/Library/Application Support/DayPrivileges/Policy"

#define kMTAdminGroupID                             80
#define kMTExpirationDefault                        540
#define kMTReasonMinLengthDefault                   10
#define kMTReasonMaxLengthDefault                   250
#define kMTFixedExpirationIntervals                 @[@0, @5, @10, @20, @30, @60, @540]
#define kMTRemoteLoggingRetryIntervals              @[@300, @900, @1800, @3600]
#define kMTRevokeAtLoginThreshold                   60
#define kMTQueuedEventsMaxDefault                   20
#define kMTQueuedEventsTreatAsDelayedInterval       5
#define kMTRenewalNotificationIntervalDefault       1
#define kMTMaximumPolicySize                        5242880

#define kMTEnforcedPrivilegeTypeNone                @"none"
#define kMTEnforcedPrivilegeTypeAdmin               @"admin"
#define kMTEnforcedPrivilegeTypeUser                @"user"

#define kMTRemoteLoggingServerTypeSyslog            @"syslog"
#define kMTRemoteLoggingServerTypeWebhook           @"webhook"

// NSUserDefaults
#define kMTDefaultsExpirationIntervalKey                    @"ExpirationInterval"
#define kMTDefaultsExpirationIntervalMaxKey                 @"ExpirationIntervalMax"
#define kMTDefaultsMaxIntervalInitialKey                    @"MaxIntervalInitial"
#define kMTDefaultsEnforcePrivilegesKey                     @"EnforcePrivileges"
#define kMTDefaultsAuthRequiredKey                          @"RequireAuthentication"
#define kMTDefaultsAuthCLIBiometricsAllowedKey              @"AllowCLIBiometricAuthentication"
#define kMTDefaultsAuthRequireBiometricsKey                 @"RequireBiometricAuthentication"
#define kMTDefaultsAuthBiometricsFallbackTypeKey            @"BiometricsFallbackType"
#define kMTDefaultsLimitToUserKey                           @"LimitToUser"
#define kMTDefaultsLimitToGroupKey                          @"LimitToGroup"
#define kMTDefaultsRequireReasonKey                         @"ReasonRequired"
#define kMTDefaultsReasonMinLengthKey                       @"ReasonMinLength"
#define kMTDefaultsReasonMaxLengthKey                       @"ReasonMaxLength"
#define kMTDefaultsReasonPresetsKey                         @"ReasonPresetList"
#define kMTDefaultsReasonCheckingEnabledKey                 @"ReasonCheckingEnabled"
#define kMTDefaultsReasonStrictPresetsKey                   @"ReasonStrictPresetList"
#define kMTDefaultsRemoteLoggingKey                         @"RemoteLogging"
#define kMTDefaultsRemoteLoggingServerTypeKey               @"ServerType"
#define kMTDefaultsRemoteLoggingServerAddressKey            @"ServerAddress"
#define kMTDefaultsRemoteLoggingSyslogOptionsKey            @"SyslogOptions"
#define kMTDefaultsRemoteLoggingSyslogServerPortKey         @"ServerPort"
#define kMTDefaultsRemoteLoggingSyslogUseTLSKey             @"UseTLS"
#define kMTDefaultsRemoteLoggingSyslogFacilityKey           @"LogFacility"
#define kMTDefaultsRemoteLoggingSyslogSeverityKey           @"LogSeverity"
#define kMTDefaultsRemoteLoggingSyslogMaxSizeKey            @"MaximumMessageSize"
#define kMTDefaultsRemoteLoggingSyslogFormatKey             @"MessageFormat"
#define kMTDefaultsRemoteLoggingSyslogSDKey                 @"StructuredData"
#define kMTDefaultsRemoteLoggingWebhookDataKey              @"WebhookCustomData"
#define kMTDefaultsRemoteLoggingQueueEventsKey              @"QueueUnsentEvents"
#define kMTDefaultsRemoteLoggingQueuedEventsMaxKey          @"QueuedEventsMax"
#define kMTDefaultsHideOtherWindowsKey                      @"HideOtherWindows"
#define kMTDefaultsRevokeAtLoginKey                         @"RevokePrivilegesAtLogin"
#define kMTDefaultsRevokeAfterSystemTimeChangeKey           @"RevokePrivilegesAfterSystemTimeChange"
#define kMTDefaultsRevokeOnScreenLockKey                    @"RevokePrivilegesOnScreenLock"
#define kMTDefaultsRevokeAtLoginExcludedUsersKey            @"RevokeAtLoginExcludedUsers"
#define kMTDefaultsRevokeAfterTimeChangeExcludedUsersKey    @"RevokeAfterTimeChangeExcludedUsers"
#define kMTDefaultsRevokeOnScreenLockExcludedUsersKey       @"RevokeOnScreenLockExcludedUsers"
#define kMTDefaultsAutomaticRevocationExcludedUsersKey      @"AutomaticRevocationExcludedUsers"
#define kMTDefaultsPostChangeExecutablePathKey              @"PostChangeExecutablePath"
#define kMTDefaultsPostChangeExecutableChecksumKey          @"PostChangeExecutableChecksum"
#define kMTDefaultsPostChangeActionOnGrantOnlyKey           @"PostChangeActionOnGrantOnly"
#define kMTDefaultsAgentTimerExpirationKey                  @"TimerExpires"
#define kMTDefaultsUnhideOtherWindowsKey                    @"UnhideOtherWindows"
#define kMTDefaultsHideSettingsButtonKey                    @"HideSettingsButton"
#define kMTDefaultsHideSettingsFromDockMenuKey              @"HideSettingsFromDockMenu"
#define kMTDefaultsHideSettingsFromStatusItemKey            @"HideSettingsFromStatusItem"
#define kMTDefaultsAllowPrivilegeRenewalKey                 @"AllowPrivilegeRenewal"
#define kMTDefaultsRenewalFollowsAuthSettingKey             @"RenewalFollowsAuthSetting"
#define kMTDefaultsRenewalNotificationIntervalKey           @"RenewalNotificationInterval"
#define kMTDefaultsAutoRenewalProcessPathsKey               @"AutoRenewalProcessPaths"
#define kMTDefaultsHideHelpButtonKey                        @"HideHelpButton"
#define kMTDefaultsHelpButtonCustomURLKey                   @"HelpButtonCustomURL"
#define kMTDefaultsPassReasonToExecutableKey                @"PassReasonToExecutable"
#define kMTDefaultsShowInMenuBarKey                         @"ShowInMenuBar"
#define kMTDefaultsShowRemainingTimeInMenuBarKey            @"ShowRemainingTimeInMenuBar"
#define kMTDefaultsSettingsSelectedTabKey                   @"SettingsSelectedTab"
#define kMTDefaultsEnableSmartCardSupportKey                @"EnableSmartCardSupport"
#define kMTDefaultsRenewalCustomActionKey                   @"RenewalCustomAction"
#define kMTDefaultsRenewalCustomActionPathKey               @"ActionExecutablePath"
#define kMTDefaultsRenewalCustomActionChecksumKey           @"ActionExecutableChecksum"
#define kMTDefaultsRenewalCustomActionIntervalKey           @"ActionNotificationInterval"
#define kMTDefaultsUnexpectedPrivilegeStateKey              @"UnexpectedPrivilegeState"
#define kMTDefaultsForceUpdatePrebootVolumeKey              @"ForceUpdatePrebootVolume"
#define kMTDefaultsIconAppearanceThemeKey                   @"AppleIconAppearanceTheme"
#define kMTDefaultsIconAppearanceTintColorKey               @"AppleIconAppearanceTintColor"
#define kMTDefaultsEnableSystemExtensionKey                 @"EnableSystemExtension"
#define kMTDefaultsUsagePolicyKey                           @"UsagePolicy"
#define kMTDefaultsUsagePolicyAcceptedKey                   @"UsagePolicyAccepted"

// NSNotification
#define kMTNotificationNamePrivilegesDidChange      @"se.karleklund.dayprivileges.DayPrivilegesDidChange"
#define kMTNotificationNameExpirationTimeLeft       @"se.karleklund.dayprivileges.ExpirationTimeLeft"
#define kMTNotificationNameConfigDidChange          @"se.karleklund.dayprivileges.ConfigDidChange"
#define kMTNotificationCategoryIdentifier           @"se.karleklund.dayprivileges.action"
#define kMTNotificationActionIdentifierRenew        @"se.karleklund.dayprivileges.action.renew"
#define kMTNotificationNameAdminGroupDidChange      @"se.karleklund.dayprivileges.AdminGroupDidChange"
#define kMTNotificationNameScreenIsLocked           @"com.apple.screenIsLocked"

// NSNotification user info keys
#define kMTNotificationKeyTimeLeft                  @"TimeLeft"
#define kMTNotificationKeyPreferencesChanged        @"PreferenceKey"

// System extension status
#define kMTExtensionStatusEnabled       @"enabled"
#define kMTExtensionStatusDisabled      @"disabled"
#define kMTExtensionStatusSuspended     @"suspended"
#define kMTExtensionStatusWaiting       @"waiting for full disk access"

// Logging
#define kMTLogPersistentSubsystem       "com.apple.defaults"
#define kMTLogPersistentCategory        "audit"
