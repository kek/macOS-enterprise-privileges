"""Test the production CLI using doubles and a pseudo-terminal, never real privileges."""
import errno
import os
from pathlib import Path
import pty
import select
import subprocess
import sys
import time

executable = str(Path(sys.argv[1]).resolve())


def run(arguments, settings=(), prompts=(), expected=0, contains="", terminal=False):
    env = {key: value for key, value in os.environ.items() if not key.startswith("TEST_")}
    env.update({"TEST_" + name: "1" for name in settings})
    if terminal:
        # A separate controlling terminal lets readpassphrase read without touching
        # the developer's terminal. The child inherits no real authentication.
        pid, master = pty.fork()
        if pid == 0:
            os.execve(executable, [executable, *arguments], env)
        output = b""
        pending = list(prompts)
        prompt_offset = 0
        deadline = time.monotonic() + 10
        try:
            while time.monotonic() < deadline:
                if select.select([master], [], [], 0.1)[0]:
                    try:
                        chunk = os.read(master, 4096)
                    except OSError as error:
                        if error.errno == errno.EIO:
                            break
                        raise
                    if not chunk:
                        break
                    output += chunk
                    if pending and pending[0][0].encode() in output[prompt_offset:]:
                        _, answer = pending.pop(0)
                        prompt_offset = len(output)
                        os.write(master, answer.encode())
            else:
                os.kill(pid, 9)
                raise AssertionError(f"CLI hung: {output!r}")
        finally:
            os.close(master)
            _, status = os.waitpid(pid, 0)
        result_code = os.waitstatus_to_exitcode(status)
        text = output.decode(errors="replace")
        assert not pending, (pending, text)
    else:
        result = subprocess.run([executable, *arguments], env=env, input="", text=True,
                                capture_output=True, timeout=10)
        result_code, text = result.returncode, result.stdout + result.stderr
    assert result_code == expected, (arguments, result_code, text)
    assert contains in text, (contains, text)
    assert "FAIL:" not in text, text
    if expected:
        assert "TEST: grant requested" not in text and "TEST: renewal requested" not in text, text
    return text


run(["--help"], contains="No authentication dialogs")
run(["--status"], contains="standard user privileges")
run(["--add"], contains="TEST: grant requested")
run(["--remove"], ["ADMIN"], contains="TEST: revocation requested")
run(["--add"], ["AUTH", "BIOMETRIC"], expected=1, contains="requires biometric")
run(["--add"], ["AUTH"], expected=1, contains="requires an interactive terminal")
run(["--add"], ["POLICY"], expected=8, contains="Test usage policy")
run(["--add"], ["REASON"], expected=4, contains="Supply --reason")
run(["--add", "--reason", "Install development tools"], ["REASON"], contains="TEST: grant requested")
run(["--add", "--reason", "short"], ["REASON"], expected=4)
run(["--add", "--reason", "x" * 251], ["REASON"], expected=4)
run(["--add"], ["RESTRICTED"], contains="restricted the use")
run(["--add"], ["POLICY"], [("Type yes", "no\n")], expected=8, terminal=True)
run(["--add"], ["POLICY"], [("Type yes", "\x04")], expected=8, terminal=True)
run(["--add"], ["REASON"], [("250 characters):", "\x04")], expected=4, terminal=True)
run(["--add"], ["REASON"], [("250 characters):", "short\n"),
    ("250 characters):", "Install development tools\n")], contains="TEST: grant requested", terminal=True)
text = run(["--add"], ["AUTH", "POLICY", "REASON"], [
    ("Type yes", "yes\n"),
    ("250 characters):", "Install development tools\n"),
    ("account password:", "correct-password\n"),
], terminal=True, contains="TEST: grant requested")
assert "correct-password" not in text, ("Password must not be echoed", text)
run(["--add"], ["AUTH"], [("account password:", "wrong\n")] * 3,
    expected=1, contains="3 incorrect", terminal=True)
run(["--add"], ["AUTH", "ADMIN"], [("account password:", "correct-password\n")],
    contains="TEST: renewal requested", terminal=True)
print("PASS: terminal-only grant, renewal, revocation, policy acceptance, reasons, hidden password, biometric rejection, and EOF handling")
