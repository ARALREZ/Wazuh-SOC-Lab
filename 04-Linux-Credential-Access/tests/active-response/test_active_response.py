#!/usr/bin/env python3
# Mock-based tests: command shims ensure no real account or password is touched.
from __future__ import annotations

import json
import os
import subprocess
import tempfile
import shutil
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT / "scripts/response/p04-lock-test-account.sh"

JQ_BINARY = shutil.which("jq")
if JQ_BINARY is None:
    raise SystemExit("jq is required to run the Active Response tests")


ID = r'''#!/usr/bin/env bash
if [[ "$#" == 1 && ( "$1" == p04-labuser || "$1" == aralrez ) ]]; then exit 0; fi
if [[ "$#" == 2 && "$1" == -u && "$2" == p04-labuser ]]; then echo 1008; exit 0; fi
if [[ "$#" == 2 && "$1" == -u && "$2" == aralrez ]]; then echo 1000; exit 0; fi
exit 1
'''

PASSWD = r'''#!/usr/bin/env bash
set -euo pipefail
[[ "$2" == p04-labuser ]] || exit 2
case "$1" in
 -S) printf 'p04-labuser %s 2026-12-21 0 99999 7 -1\n' "$(cat "$P04_TEST_PASSWORD_STATE")" ;;
 -l) printf L > "$P04_TEST_PASSWORD_STATE" ;;
 *) exit 2 ;;
esac
'''

GETENT = r'''#!/usr/bin/env bash
[[ "$1" == shadow && "$2" == p04-labuser ]] || exit 2
printf 'p04-labuser:!:20000:0:99999:7::%s:\n' "$(cat "$P04_TEST_EXPIRY")"
'''

USERMOD = r'''#!/usr/bin/env bash
[[ "$1" == --expiredate && "$2" == 1970-01-02 && "$3" == p04-labuser ]] || exit 2
printf '1' > "$P04_TEST_EXPIRY"
printf 'usermod-expire\n' >> "$P04_TEST_ACTIONS"
'''

SSHD = r'''#!/usr/bin/env bash
[[ "$1" == -T ]] || exit 2
printf 'usepam %s\n' "$(cat "$P04_TEST_USEPAM")"
'''

LOGINCTL = r'''#!/usr/bin/env bash
case "$1" in
 terminate-user)
   [[ "$2" == p04-labuser ]] || exit 2
   printf 'terminate-user\n' >> "$P04_TEST_ACTIONS"
   ;;
 --signal=SIGKILL)
   [[ "$2" == kill-user && "$3" == p04-labuser ]] || exit 2
   printf 'kill-user\n' >> "$P04_TEST_ACTIONS"
   printf none > "$P04_TEST_PROCESS_MODE"
   ;;
 *) exit 2 ;;
esac
'''

PGREP = r'''#!/usr/bin/env bash
[[ "$1" == -u && "$2" == 1008 ]] || exit 2
[[ "$(cat "$P04_TEST_PROCESS_MODE")" == leftover ]] && exit 0
exit 1
'''


def alert(command="add", rule="100042", agent="001", auid="1008"):
    audit = {} if auid is None else {"auid": auid}
    return {
        "command": command,
        "parameters": {
            "alert": {
                "rule": {"id": rule},
                "agent": {"id": agent},
                "data": {"audit": audit},
            }
        },
    }


def run_case(name, payload, initial_password, initial_expiry, usepam, process_mode,
             expected_password, expected_expiry, expected_log, expected_rc=0,
             expect_kill=False):
    with tempfile.TemporaryDirectory(prefix="p04-ar-") as tmp:
        root = Path(tmp)
        bind = root / "bin"
        bind.mkdir()
        shims = {
            "id": ID, "passwd": PASSWD, "getent": GETENT,
            "usermod": USERMOD, "sshd": SSHD, "loginctl": LOGINCTL, "pgrep": PGREP,
        }
        jq_link = bind / "jq"
        jq_link.symlink_to(JQ_BINARY)
        for name_, body in shims.items():
            executable = bind / name_
            executable.write_text(body)
            executable.chmod(0o755)

        files = {
            "P04_TEST_PASSWORD_STATE": ("password", initial_password),
            "P04_TEST_EXPIRY": ("expiry", initial_expiry),
            "P04_TEST_USEPAM": ("usepam", usepam),
            "P04_TEST_PROCESS_MODE": ("process-mode", process_mode),
            "P04_TEST_ACTIONS": ("actions", ""),
        }
        env = os.environ.copy()
        for key, (filename, value) in files.items():
            file_path = root / filename
            file_path.write_text(value)
            env[key] = str(file_path)
        log = root / "response.log"
        env.update({"PATH": f"{bind}:{env.get('PATH', '')}", "P04_LOG_FILE": str(log)})

        proc = subprocess.run([str(SCRIPT)], input=payload, text=True,
                              capture_output=True, env=env, timeout=15)
        actual_password = (root / "password").read_text()
        actual_expiry = (root / "expiry").read_text()
        actual_log = log.read_text() if log.exists() else ""
        actions = (root / "actions").read_text()
        kill_ok = ("kill-user\n" in actions) == expect_kill
        ok = (proc.returncode == expected_rc and actual_password == expected_password
              and actual_expiry == expected_expiry and expected_log in actual_log and kill_ok)
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: rc={proc.returncode}, password={actual_password}, expiry={actual_expiry}, actions={actions.strip().replace(chr(10), ',')}")
        if not ok:
            print("stdout:", proc.stdout, "stderr:", proc.stderr, "log:", actual_log)
        return ok


def main():
    if not SCRIPT.is_file():
        print(f"Missing script: {SCRIPT}")
        return 2
    valid = json.dumps(alert()) + "\n"
    cases = [
        ("valid add contains account", valid, "P", "", "yes", "none", "L", "1", "CONTAINED", 0, False),
        ("wrong rule", json.dumps(alert(rule="100041")) + "\n", "P", "", "yes", "none", "P", "", "unexpected rule ID", 0, False),
        ("wrong agent", json.dumps(alert(agent="002")) + "\n", "P", "", "yes", "none", "P", "", "unexpected Agent ID", 0, False),
        ("wrong AUID", json.dumps(alert(auid="1000")) + "\n", "P", "", "yes", "none", "P", "", "does not match", 0, False),
        ("missing AUID", json.dumps(alert(auid=None)) + "\n", "P", "", "yes", "none", "P", "", "missing or invalid audit.auid", 0, False),
        ("already contained is idempotent", valid, "L", "1", "yes", "none", "L", "1", "CONTAINED", 0, False),
        ("leftover process gets SIGKILL", valid, "P", "", "yes", "leftover", "L", "1", "CONTAINED", 0, True),
        ("PAM disabled refuses", valid, "P", "", "no", "none", "P", "", "UsePAM is not yes", 1, False),
        ("unexpected existing expiration refuses", valid, "P", "20000", "yes", "none", "P", "20000", "pre-existing account expiration", 1, False),
        ("invalid JSON", "{bad-json}\n", "P", "", "yes", "none", "P", "", "invalid JSON", 1, False),
        ("delete action is ignored", json.dumps(alert(command="delete")) + "\n", "P", "", "yes", "none", "P", "", "unsupported command", 0, False),
    ]
    results = [run_case(*case) for case in cases]
    passed = sum(results)
    failed = len(results) - passed
    print(f"\nSummary: {passed}/{len(results)} PASS, {failed} FAIL")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
