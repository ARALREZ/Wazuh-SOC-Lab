#!/usr/bin/env python3

import fcntl
import hashlib
import json
import os
import re
import stat
import subprocess
import sys

from datetime import datetime, timezone


WATCH_ROOT = "/opt/wazuh-fim-lab/watch"
QUARANTINE_PARENT = "/var/lib/wazuh-project03"
QUARANTINE_ROOT = QUARANTINE_PARENT + "/quarantine"

TOOL = "/usr/local/sbin/wazuh-project03-quarantine"

AUDIT_LOG = "/var/log/wazuh-project03-active-response-canary.jsonl"
STATE_DIR = QUARANTINE_PARENT + "/active-response-state"
LOCK_FILE = QUARANTINE_PARENT + "/active-response.lock"

MARKER = b"P03_AUTO_QUARANTINE_CANARY\n"
MAX_INPUT = 1024 * 1024
MAX_CANARY_SIZE = 65536
TIMEOUT = 90

CANARY_RE = re.compile(
    r"p03-ar-canary-([A-Za-z0-9][A-Za-z0-9_-]{0,63})\.txt"
)

SHA256_RE = re.compile(r"[0-9a-f]{64}")
ALERT_ID_RE = re.compile(r"[A-Za-z0-9._:-]{1,128}")


class Rejected(Exception):
    pass


class Replay(Rejected):
    pass


def fail(message):
    raise Rejected(message)


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def write_all(fd, data):
    view = memoryview(data)

    while view:
        count = os.write(fd, view)

        if count <= 0:
            raise OSError("Incomplete write")

        view = view[count:]


def open_audit_log():
    parent = os.path.dirname(AUDIT_LOG)
    parent_st = os.lstat(parent)

    if not stat.S_ISDIR(parent_st.st_mode) or parent_st.st_uid != 0:
        fail("Audit log parent is not a root-owned directory")

    flags = (
        os.O_WRONLY
        | os.O_APPEND
        | os.O_CREAT
        | os.O_CLOEXEC
        | os.O_NOFOLLOW
    )

    fd = os.open(AUDIT_LOG, flags, 0o600)
    st = os.fstat(fd)

    if not stat.S_ISREG(st.st_mode) or st.st_uid != 0 or st.st_nlink != 1:
        os.close(fd)
        fail("Audit log must be a root-owned regular file without hard links")

    os.fchmod(fd, 0o600)
    return fd


def ensure_state_dir():
    parent_st = os.lstat(QUARANTINE_PARENT)

    if (
        not stat.S_ISDIR(parent_st.st_mode)
        or stat.S_ISLNK(parent_st.st_mode)
        or parent_st.st_uid != 0
        or stat.S_IMODE(parent_st.st_mode) != 0o700
    ):
        fail("Quarantine parent must be root:root mode 0700")

    try:
        os.mkdir(STATE_DIR, 0o700)
    except FileExistsError:
        pass

    st = os.lstat(STATE_DIR)

    if (
        not stat.S_ISDIR(st.st_mode)
        or stat.S_ISLNK(st.st_mode)
        or st.st_uid != 0
        or stat.S_IMODE(st.st_mode) != 0o700
    ):
        fail("Active Response state directory must be root:root mode 0700")


def open_runtime_lock():
    flags = (
        os.O_RDWR
        | os.O_CREAT
        | os.O_CLOEXEC
        | os.O_NOFOLLOW
    )

    fd = os.open(LOCK_FILE, flags, 0o600)
    st = os.fstat(fd)

    if not stat.S_ISREG(st.st_mode) or st.st_uid != 0 or st.st_nlink != 1:
        os.close(fd)
        fail("Active Response lock must be a root-owned regular file")

    os.fchmod(fd, 0o600)

    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    return fd


def append_audit(fd, context, action, item=None, error=None):
    record = {
        "timestamp": timestamp(),
        "test_id": context.get("test_id"),
        "alert_id": context.get("alert_id"),
        "rule_id": context.get("rule_id"),
        "agent_id": context.get("agent_id"),
        "original_path": context.get("path"),
        "expected_sha256": context.get("sha256"),
        "execution_result": action,
        "quarantine_item": item,
        "error_reason": error,
    }

    data = (
        json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n"
    ).encode("utf-8")

    write_all(fd, data)
    os.fsync(fd)


def state_path(alert_id):
    key = hashlib.sha256(alert_id.encode("utf-8")).hexdigest()
    return os.path.join(STATE_DIR, key + ".json")


def create_state(path, context):
    flags = (
        os.O_WRONLY
        | os.O_CREAT
        | os.O_EXCL
        | os.O_CLOEXEC
        | os.O_NOFOLLOW
    )

    fd = os.open(path, flags, 0o600)

    try:
        st = os.fstat(fd)

        if not stat.S_ISREG(st.st_mode) or st.st_uid != 0:
            fail("Invalid replay-state file")

        data = {
            "alert_id": context["alert_id"],
            "status": "started",
            "timestamp": timestamp(),
            "path": context["path"],
            "sha256": context["sha256"],
        }

        write_all(
            fd,
            (json.dumps(data, sort_keys=True) + "\n").encode("utf-8")
        )
        os.fsync(fd)
    finally:
        os.close(fd)


def update_state(path, context, status, item=None, error=None):
    flags = os.O_WRONLY | os.O_TRUNC | os.O_CLOEXEC | os.O_NOFOLLOW
    fd = os.open(path, flags)

    try:
        st = os.fstat(fd)

        if not stat.S_ISREG(st.st_mode) or st.st_uid != 0:
            fail("Invalid replay-state file during update")

        data = {
            "alert_id": context["alert_id"],
            "status": status,
            "timestamp": timestamp(),
            "path": context["path"],
            "sha256": context["sha256"],
            "quarantine_item": item,
            "error": error,
        }

        write_all(
            fd,
            (json.dumps(data, sort_keys=True) + "\n").encode("utf-8")
        )
        os.fsync(fd)
    finally:
        os.close(fd)


def parse_message(raw):
    if not raw or len(raw) > MAX_INPUT:
        fail("Empty or oversized Active Response input")

    try:
        message = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        fail("Invalid UTF-8 JSON input")

    if not isinstance(message, dict):
        fail("JSON root must be an object")

    if type(message.get("version")) is not int or message["version"] != 1:
        fail("Unsupported Active Response protocol version")

    if message.get("command") != "add":
        fail("Only stateless add command is accepted")

    parameters = message.get("parameters")
    if not isinstance(parameters, dict):
        fail("Missing parameters object")

    extra_args = parameters.get("extra_args")
    if not isinstance(extra_args, list) or extra_args:
        fail("Only empty extra_args is accepted")

    alert = parameters.get("alert")
    if not isinstance(alert, dict):
        fail("Missing alert object")

    rule = alert.get("rule")
    agent = alert.get("agent")
    syscheck = alert.get("syscheck")

    if not all(isinstance(x, dict) for x in (rule, agent, syscheck)):
        fail("Missing rule, agent or syscheck object")

    rule_id = str(rule.get("id", ""))
    level = str(rule.get("level", ""))
    agent_id = str(agent.get("id", ""))
    alert_id = alert.get("id")
    event = syscheck.get("event")
    path = syscheck.get("path")
    digest = syscheck.get("sha256_after")

    if rule_id != "100038" or level != "12":
        fail("Unexpected rule ID or level")

    if agent_id != "001":
        fail("Unexpected Agent ID")

    if not isinstance(alert_id, str) or not ALERT_ID_RE.fullmatch(alert_id):
        fail("Missing or invalid alert ID")

    if event != "added":
        fail("Only syscheck added events are accepted")

    if not isinstance(path, str) or not isinstance(digest, str):
        fail("Missing source path or SHA256")

    if not SHA256_RE.fullmatch(digest):
        fail("Invalid SHA256 format")

    if "\x00" in path or "\n" in path or "\r" in path:
        fail("Control characters in source path")

    if os.path.dirname(path) != WATCH_ROOT:
        fail("Source must be a direct child of the watch directory")

    name_match = CANARY_RE.fullmatch(os.path.basename(path))
    if not name_match:
        fail("Invalid canary filename")

    return {
        "alert_id": alert_id,
        "rule_id": rule_id,
        "agent_id": agent_id,
        "path": path,
        "sha256": digest,
        "test_id": name_match.group(1),
    }


def file_signature(st):
    return (
        st.st_dev,
        st.st_ino,
        st.st_size,
        st.st_uid,
        st.st_gid,
        st.st_mode,
        st.st_mtime_ns,
        st.st_ctime_ns,
        st.st_nlink,
    )


def inspect_source(context):
    root_st = os.lstat(WATCH_ROOT)

    if not stat.S_ISDIR(root_st.st_mode) or stat.S_ISLNK(root_st.st_mode):
        fail("Watch root must be a real directory")

    if os.path.realpath(WATCH_ROOT) != WATCH_ROOT:
        fail("Watch root is not canonical")

    path = context["path"]

    if os.path.realpath(path) != path:
        fail("Source path is not canonical")

    before = os.lstat(path)

    if not stat.S_ISREG(before.st_mode) or stat.S_ISLNK(before.st_mode):
        fail("Source must be a regular non-symlink file")

    if before.st_nlink != 1:
        fail("Hard-linked files are rejected")

    if before.st_size > MAX_CANARY_SIZE:
        fail("Canary exceeds maximum permitted size")

    flags = os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW
    fd = os.open(path, flags)

    try:
        opened = os.fstat(fd)

        if (
            not stat.S_ISREG(opened.st_mode)
            or opened.st_nlink != 1
            or file_signature(opened) != file_signature(before)
        ):
            fail("Source identity changed during open")

        with os.fdopen(os.dup(fd), "rb") as stream:
            first_line = stream.readline(257)

            if first_line != MARKER:
                fail("Required canary marker is missing")

            digest = hashlib.sha256()
            digest.update(first_line)

            for chunk in iter(lambda: stream.read(65536), b""):
                digest.update(chunk)

        after = os.fstat(fd)

        if file_signature(opened) != file_signature(after):
            fail("Source changed during hash calculation")

        if digest.hexdigest() != context["sha256"]:
            fail("Current file SHA256 differs from alert SHA256")

    finally:
        os.close(fd)


def verify_utility():
    try:
        st = os.lstat(TOOL)
    except OSError as exc:
        fail(f"Quarantine utility unavailable: {exc}")

    if (
        not stat.S_ISREG(st.st_mode)
        or stat.S_ISLNK(st.st_mode)
        or st.st_uid != 0
        or st.st_gid != 0
        or stat.S_IMODE(st.st_mode) != 0o750
        or not os.access(TOOL, os.X_OK)
    ):
        fail("Quarantine utility is missing or unsafe")


def hash_file(path):
    flags = os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW
    fd = os.open(path, flags)

    try:
        st = os.fstat(fd)

        if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
            fail("Invalid quarantine payload")

        digest = hashlib.sha256()

        for chunk in iter(lambda: os.read(fd, 65536), b""):
            digest.update(chunk)

        return digest.hexdigest()
    finally:
        os.close(fd)


def verify_quarantine_result(context, stdout):
    matches = re.findall(r"(?m)^ITEM: (.+)$", stdout)

    if len(matches) != 1:
        fail("Quarantine utility did not return exactly one item path")

    item = matches[0]

    root_st = os.lstat(QUARANTINE_ROOT)

    if (
        not stat.S_ISDIR(root_st.st_mode)
        or root_st.st_uid != 0
        or stat.S_IMODE(root_st.st_mode) != 0o700
    ):
        fail("Quarantine root is not secure")

    if (
        os.path.dirname(item) != QUARANTINE_ROOT
        or not re.fullmatch(r"item\.[A-Za-z0-9]+", os.path.basename(item))
        or os.path.realpath(item) != item
    ):
        fail("Utility returned an unexpected quarantine path")

    item_st = os.lstat(item)

    if (
        not stat.S_ISDIR(item_st.st_mode)
        or stat.S_ISLNK(item_st.st_mode)
        or item_st.st_uid != 0
        or stat.S_IMODE(item_st.st_mode) != 0o700
    ):
        fail("Quarantine item permissions or ownership are invalid")

    payload = os.path.join(item, "payload")
    manifest = os.path.join(item, "manifest.json")

    payload_st = os.lstat(payload)
    manifest_st = os.lstat(manifest)

    if (
        not stat.S_ISREG(payload_st.st_mode)
        or stat.S_ISLNK(payload_st.st_mode)
        or payload_st.st_nlink != 1
    ):
        fail("Quarantine payload is missing or unsafe")

    if (
        not stat.S_ISREG(manifest_st.st_mode)
        or stat.S_ISLNK(manifest_st.st_mode)
        or manifest_st.st_uid != 0
        or stat.S_IMODE(manifest_st.st_mode) != 0o600
    ):
        fail("Quarantine manifest is missing or unsafe")

    with open(manifest, encoding="utf-8") as stream:
        data = json.load(stream)

    if (
        data.get("version") != 2
        or data.get("original_path") != context["path"]
        or data.get("sha256") != context["sha256"]
    ):
        fail("Manifest does not match the original alert")

    if hash_file(payload) != context["sha256"]:
        fail("Quarantine payload SHA256 mismatch")

    if os.path.lexists(context["path"]):
        fail("Original source still exists after quarantine")

    return item


def execute_quarantine(context):
    verify_utility()
    inspect_source(context)

    result = subprocess.run(
        [
            TOOL,
            "quarantine",
            context["path"],
            context["sha256"],
        ],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=TIMEOUT,
        check=False,
        shell=False,
        env={
            "PATH": "/usr/sbin:/usr/bin:/sbin:/bin",
            "LANG": "C.UTF-8",
            "LC_ALL": "C.UTF-8",
        },
    )

    if result.returncode != 0:
        raise RuntimeError(
            "Quarantine utility returned "
            + str(result.returncode)
            + ": "
            + result.stderr[:1000]
        )

    return verify_quarantine_result(context, result.stdout)


def main():
    if os.geteuid() != 0:
        print("[ERROR] Active Response must run as root", file=sys.stderr)
        return 1

    audit_fd = None
    lock_fd = None
    context = {}
    marker = None
    marker_created = False

    try:
        # Fail closed: no quarantine if the audit destination is unavailable.
        audit_fd = open_audit_log()

        ensure_state_dir()
        lock_fd = open_runtime_lock()

        raw = sys.stdin.buffer.readline(MAX_INPUT + 1)
        context = parse_message(raw)

        marker = state_path(context["alert_id"])

        try:
            create_state(marker, context)
            marker_created = True
        except FileExistsError:
            raise Replay("Alert ID has already been processed")

        append_audit(
            audit_fd,
            context,
            "accepted",
        )

        item = execute_quarantine(context)

        update_state(
            marker,
            context,
            "success",
            item=item,
        )

        append_audit(
            audit_fd,
            context,
            "quarantine_succeeded",
            item=item,
        )

        return 0

    except Exception as exc:
        error = str(exc)[:1000]

        if audit_fd is not None:
            action = (
                "failed"
                if marker_created
                else (
                    "replay_rejected"
                    if isinstance(exc, Replay)
                    else "rejected"
                )
            )

            try:
                append_audit(
                    audit_fd,
                    context,
                    action,
                    error=error,
                )
            except Exception:
                print(
                    "[CRITICAL] Could not write adapter audit record",
                    file=sys.stderr,
                )

        if marker_created and marker is not None:
            try:
                update_state(
                    marker,
                    context,
                    "failed",
                    error=error,
                )
            except Exception:
                print(
                    "[CRITICAL] Could not update replay state",
                    file=sys.stderr,
                )

        print("[ERROR] " + error, file=sys.stderr)
        return 1

    finally:
        if lock_fd is not None:
            os.close(lock_fd)

        if audit_fd is not None:
            os.close(audit_fd)


if __name__ == "__main__":
    raise SystemExit(main())
