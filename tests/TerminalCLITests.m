// Exercise the real CLI control flow with in-memory policy and user doubles.
// No installed settings, launch services, or group memberships are touched.
#define main DayPrivilegesCLIEntryPoint
#import "../source/DayPrivilegesCLI/main.m"
#undef main
#import <objc/runtime.h>

static BOOL verifiedPassword = NO;
static BOOL acceptedPolicy = NO;

static BOOL option(const char *name)
{
    return getenv(name) != NULL;
}

// Test initializers deliberately skip production settings and XPC setup.
#pragma clang diagnostic ignored "-Wobjc-designated-initializers"
@interface TerminalTestUser : MTPrivilegesUser
@end
@implementation TerminalTestUser
- (instancetype)init { return self; }
- (NSString *)userName { return @"test-user"; }
- (BOOL)useIsRestricted { return option("TEST_RESTRICTED"); }
- (BOOL)hasAdminPrivileges { return option("TEST_ADMIN"); }
- (void)authenticateWithCompletionHandler:(void (^)(BOOL, NSError *))handler
{
    fprintf(stderr, "FAIL: graphical authentication was invoked\n");
    exit(99);
}
- (void)requestAdminPrivilegesWithReason:(NSString *)reason completionHandler:(void (^)(BOOL))handler
{
    if ((option("TEST_AUTH") && !verifiedPassword) ||
        (option("TEST_POLICY") && !acceptedPolicy) ||
        (option("TEST_REASON") && reason.length < 10)) { exit(98); }
    fprintf(stderr, "TEST: grant requested\n");
    handler(YES);
}
- (void)renewAdminPrivilegesWithCompletionHandler:(void (^)(BOOL))handler
{
    if (option("TEST_AUTH") && !verifiedPassword) { exit(98); }
    fprintf(stderr, "TEST: renewal requested\n");
    handler(YES);
}
- (void)revokeAdminPrivilegesWithCompletionHandler:(void (^)(BOOL))handler
{
    fprintf(stderr, "TEST: revocation requested\n");
    handler(YES);
}
@end

@interface TerminalTestPolicy : MTPrivileges
@end
@implementation TerminalTestPolicy
- (instancetype)init { return self; }
- (MTPrivilegesUser *)currentUser { return [TerminalTestUser new]; }
- (BOOL)authenticationRequired { return option("TEST_AUTH"); }
- (BOOL)allowCLIBiometricAuthentication { return YES; }
- (BOOL)biometricAuthenticationRequired { return option("TEST_BIOMETRIC"); }
- (BOOL)renewalFollowsAuthSetting { return YES; }
- (BOOL)privilegeRenewalAllowed { return YES; }
- (NSInteger)expirationInterval { return 540; }
- (NSString *)enforcedPrivilegeType { return nil; }
- (BOOL)policyAccepted { return !option("TEST_POLICY") || acceptedPolicy; }
- (NSAttributedString *)policyBanner { return [[NSAttributedString alloc] initWithString:@"Test usage policy"]; }
- (void)setPolicyAccepted:(BOOL)value { acceptedPolicy = value; }
- (BOOL)reasonRequired { return option("TEST_REASON"); }
- (BOOL)checkReasonString:(NSString *)reason { return reason.length >= 10 && reason.length <= 250; }
@end

static id testPolicy(id receiver, SEL selector) NS_RETURNS_RETAINED;
static id testPolicy(id receiver, SEL selector) { return [TerminalTestPolicy new]; }
static BOOL testPassword(id receiver, SEL selector, NSString *password, NSString *user)
{
    verifiedPassword = [password isEqualToString:@"correct-password"] && [user isEqualToString:@"test-user"];
    return verifiedPassword;
}

int main(int argc, const char *argv[])
{
    @autoreleasepool {
        method_setImplementation(class_getInstanceMethod([MTPrivileges class], @selector(init)), (IMP)testPolicy);
        method_setImplementation(class_getClassMethod([MTIdentity class], @selector(verifyPassword:forUser:)), (IMP)testPassword);
        // Unit checks for the actual reader, including bounded multibyte input
        // and consuming a rejected line before the following prompt.
        FILE *stream = tmpfile();
        fputs("räksmörgås\nabcdef\nyes\n\xff\n", stream);
        rewind(stream);
        if (![MTTerminalReadLine(stream, 32) isEqualToString:@"räksmörgås"] ||
            MTTerminalReadLine(stream, 3) != nil ||
            ![MTTerminalReadLine(stream, 16) isEqualToString:@"yes"] ||
            MTTerminalReadLine(stream, 16) != nil ||
            MTTerminalReadLine(stream, 16) != nil) { return 97; }
        fclose(stream);
        return DayPrivilegesCLIEntryPoint(argc, argv);
    }
}
