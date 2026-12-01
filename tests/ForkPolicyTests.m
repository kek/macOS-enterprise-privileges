#import <Cocoa/Cocoa.h>
#import "MTPrivileges.h"
#import "Constants.h"

// Test production policy without changing account privileges or installed settings.
@interface TestDefaults : NSUserDefaults
@property NSMutableDictionary *values;
@property NSSet *forced;
@end

@implementation TestDefaults
- (id)objectForKey:(NSString *)key { return self.values[key]; }
- (NSInteger)integerForKey:(NSString *)key { return [self.values[key] integerValue]; }
- (BOOL)boolForKey:(NSString *)key { return [self.values[key] boolValue]; }
- (BOOL)objectIsForcedForKey:(NSString *)key { return [self.forced containsObject:key]; }
- (void)setObject:(id)value forKey:(NSString *)key { self.values[key] = value; }
- (void)setInteger:(NSInteger)value forKey:(NSString *)key { self.values[key] = @(value); }
- (void)setBool:(BOOL)value forKey:(NSString *)key { self.values[key] = @(value); }
- (void)removeObjectForKey:(NSString *)key { [self.values removeObjectForKey:key]; }
@end

static void check(BOOL condition, NSString *message)
{
    if (!condition) {
        NSLog(@"FAIL: %@", message);
        exit(1);
    }
}

int main(void)
{
    @autoreleasepool {
        TestDefaults *configured = [TestDefaults alloc];
        configured.values = [NSMutableDictionary dictionary];
        configured.forced = [NSSet set];
        TestDefaults *saved = [TestDefaults alloc];
        saved.values = [NSMutableDictionary dictionary];
        MTPrivileges *policy = [MTPrivileges alloc];
        [policy setValue:configured forKey:@"userDefaults"];
        [policy setValue:saved forKey:@"appGroupDefaults"];

        check(policy.expirationInterval == 540, @"Fresh defaults must be nine hours");
        check(policy.showInMenuBar, @"Menu bar must be enabled by default");
        check(policy.showRemainingTimeInMenuBar, @"Menu bar countdown must be enabled by default");
        check(!policy.expirationIntervalIsForced && !policy.showInMenuBarIsForced,
              @"Defaults must remain configurable");
        check(policy.authenticationRequired, @"Independent fork requires authentication by default");

        saved.values[kMTDefaultsExpirationIntervalKey] = @120;
        check(policy.expirationInterval == 120, @"Saved fork timeout must take effect");
        [policy setShowInMenuBar:NO];
        check(!policy.showInMenuBar && saved.values[kMTDefaultsShowInMenuBarKey] != nil,
              @"Explicitly disabling menu bar must persist");
        [policy setShowInMenuBar:YES];
        check(policy.showInMenuBar, @"Menu bar can be reenabled");
        [policy setShowRemainingTimeInMenuBar:NO];
        check(!policy.showRemainingTimeInMenuBar && saved.values[kMTDefaultsShowRemainingTimeInMenuBarKey] != nil,
              @"Explicitly disabling the countdown must persist");
        [policy setShowRemainingTimeInMenuBar:YES];
        check(policy.showRemainingTimeInMenuBar, @"Menu bar countdown can be reenabled");

        configured.values[kMTDefaultsExpirationIntervalKey] = @60;
        configured.values[kMTDefaultsExpirationIntervalMaxKey] = @30;
        configured.values[kMTDefaultsShowInMenuBarKey] = @NO;
        configured.values[kMTDefaultsShowRemainingTimeInMenuBarKey] = @NO;
        configured.values[kMTDefaultsRequireReasonKey] = @YES;
        configured.forced = [NSSet setWithArray:configured.values.allKeys];
        check(policy.expirationInterval == 30, @"Fork-specific maximum still applies");
        check(policy.expirationIntervalIsForced && policy.showInMenuBarIsForced,
              @"Fork-specific management is recognized");
        check(!policy.showInMenuBar && policy.reasonRequired,
              @"Fork-specific settings override saved defaults");
        check(!policy.showRemainingTimeInMenuBar && policy.showRemainingTimeInMenuBarIsForced,
              @"Managed countdown setting must override the saved preference");

        [configured.values removeAllObjects];
        [saved.values removeAllObjects];
        configured.forced = [NSSet set];
        check(policy.expirationInterval == 540 && policy.showInMenuBar,
              @"Clearing fork settings restores preferred defaults");
        check([kMTAppBundleIdentifier isEqualToString:@"se.karleklund.dayprivileges"],
              @"Settings must use the independent application identifier");
        check(![kMTAppGroupIdentifier containsString:@"corp.sap"], @"Shared settings must be independent");
        check(![kMTNotificationNamePrivilegesDidChange containsString:@"corp.sap"],
              @"Privilege notifications must be independent");
#if !DAYPRIVILEGES_HAS_ENDPOINT_SECURITY
        configured.values[kMTDefaultsEnableSystemExtensionKey] = @YES;
        configured.forced = [NSSet setWithObject:kMTDefaultsEnableSystemExtensionKey];
        check(!policy.enableSystemExtension && !policy.systemExtensionIsForced,
              @"Developer builds must ignore requests to activate the omitted extension");
#endif
        check([[MTPrivileges stringForDuration:540 localized:NO naturalScale:NO] length] > 0,
              @"Nine-hour duration can be formatted");
        NSLog(@"PASS: nine-hour/menu bar defaults, configuration precedence, authentication, and namespaces");
    }
    return 0;
}
