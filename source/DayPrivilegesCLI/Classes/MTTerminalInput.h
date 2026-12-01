#pragma once

#import <Foundation/Foundation.h>
#include <stdio.h>

// Read one bounded UTF-8 line. Consume oversized lines fully so their tail
// cannot become the answer to a subsequent prompt. EOF is a failed prompt.
static inline NSString *MTTerminalReadLine(FILE *stream, NSUInteger maxBytes)
{
    NSMutableData *data = [NSMutableData data];
    BOOL oversized = NO;
    int character;
    while ((character = fgetc(stream)) != EOF && character != '\n') {
        if (data.length < maxBytes) {
            unsigned char byte = (unsigned char)character;
            [data appendBytes:&byte length:1];
        } else {
            oversized = YES;
        }
    }
    if (character == EOF || ferror(stream) || oversized) { return nil; }
    NSString *line = [[NSString alloc] initWithData:data encoding:NSUTF8StringEncoding];
    if ([line hasSuffix:@"\r"]) { line = [line substringToIndex:line.length - 1]; }
    return line;
}
