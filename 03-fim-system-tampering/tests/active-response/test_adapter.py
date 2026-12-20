import hashlib
import importlib.util
import os
import subprocess
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
ADAPTER_PATH = ROOT / "scripts/response/p03-auto-quarantine-canary.py"

spec = importlib.util.spec_from_file_location("p03_adapter", ADAPTER_PATH)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)


class AdapterTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="p03-test-")
        self.addCleanup(self.temp.cleanup)

        self.root = Path(self.temp.name)
        self.watch = self.root / "watch"
        self.watch.mkdir()

        patcher = patch.object(adapter, "WATCH_ROOT", str(self.watch))
        patcher.start()
        self.addCleanup(patcher.stop)

    def valid(self, **changes):
        path = str(self.watch / "p03-ar-canary-A001.txt")
        content = adapter.MARKER + b"TEST=A001\n"
        digest = hashlib.sha256(content).hexdigest()

        alert = {
            "id": "test-alert-A001",
            "rule": {"id": "100038", "level": 12},
            "agent": {"id": "001"},
            "syscheck": {
                "event": "added",
                "path": path,
                "sha256_after": digest,
            },
        }

        mapping = {
            "alert_id": ("id", None),
            "rule_id": ("rule", "id"),
            "agent_id": ("agent", "id"),
            "event": ("syscheck", "event"),
            "path": ("syscheck", "path"),
            "sha256": ("syscheck", "sha256_after"),
        }

        for key, value in changes.items():
            first, second = mapping[key]
            if second is None:
                alert[first] = value
            else:
                alert[first][second] = value

        message = {
            "version": 1,
            "command": "add",
            "parameters": {
                "extra_args": [],
                "alert": alert,
            },
        }

        return message, content, path

    def parse(self, message):
        import json
        return adapter.parse_message(json.dumps(message).encode())

    def reject(self, message):
        with self.assertRaises(adapter.Rejected):
            self.parse(message)

    # A01
    def test_A01_valid_add(self):
        message, _, _ = self.valid()
        result = self.parse(message)
        self.assertEqual(result["rule_id"], "100038")

    # A02
    def test_A02_empty_input(self):
        with self.assertRaises(adapter.Rejected):
            adapter.parse_message(b"")

    # A03
    def test_A03_invalid_json(self):
        with self.assertRaises(adapter.Rejected):
            adapter.parse_message(b"{bad-json")

    # A04
    def test_A04_unsupported_version(self):
        message, _, _ = self.valid()
        message["version"] = 2
        self.reject(message)

    # A05
    def test_A05_wrong_command_or_extra_args(self):
        message, _, _ = self.valid()
        message["command"] = "delete"
        self.reject(message)

        message, _, _ = self.valid()
        message["parameters"]["extra_args"] = ["unexpected"]
        self.reject(message)

    # A06
    def test_A06_wrong_rule(self):
        self.reject(self.valid(rule_id="100030")[0])

    # A07
    def test_A07_wrong_agent(self):
        self.reject(self.valid(agent_id="002")[0])

    # A08
    def test_A08_wrong_event(self):
        self.reject(self.valid(event="modified")[0])

    # A09
    def test_A09_missing_alert_id(self):
        message, _, _ = self.valid()
        del message["parameters"]["alert"]["id"]
        self.reject(message)

    # A10
    def test_A10_missing_path(self):
        message, _, _ = self.valid()
        del message["parameters"]["alert"]["syscheck"]["path"]
        self.reject(message)

    # A11
    def test_A11_missing_sha256(self):
        message, _, _ = self.valid()
        del message["parameters"]["alert"]["syscheck"]["sha256_after"]
        self.reject(message)

    # A12
    def test_A12_invalid_sha256(self):
        self.reject(self.valid(sha256="invalid")[0])

    # A13
    def test_A13_outside_watch(self):
        self.reject(
            self.valid(path="/tmp/p03-ar-canary-A001.txt")[0]
        )

    # A14
    def test_A14_path_traversal(self):
        path = str(self.watch / "../watch/p03-ar-canary-A001.txt")
        self.reject(self.valid(path=path)[0])

    # A15
    def test_A15_symlink(self):
        message, content, path = self.valid()
        target = self.watch / "target.txt"
        target.write_bytes(content)
        os.symlink(target, path)

        context = self.parse(message)
        with self.assertRaises(adapter.Rejected):
            adapter.inspect_source(context)

    # A16
    def test_A16_hardlink(self):
        message, content, path = self.valid()
        Path(path).write_bytes(content)
        os.link(path, self.watch / "second-link.txt")

        context = self.parse(message)
        with self.assertRaises(adapter.Rejected):
            adapter.inspect_source(context)

    # A17
    def test_A17_fifo_and_directory(self):
        message, _, path = self.valid()
        os.mkfifo(path)

        with self.assertRaises(adapter.Rejected):
            adapter.inspect_source(self.parse(message))

        os.unlink(path)
        os.mkdir(path)

        with self.assertRaises(adapter.Rejected):
            adapter.inspect_source(self.parse(message))

    # A18
    def test_A18_wrong_filename(self):
        self.reject(
            self.valid(path=str(self.watch / "ordinary.txt"))[0]
        )

    # A19
    def test_A19_missing_marker(self):
        message, _, path = self.valid()
        Path(path).write_bytes(b"WRONG_MARKER\n")
        context = self.parse(message)

        with self.assertRaises(adapter.Rejected):
            adapter.inspect_source(context)

    # A20
    def test_A20_hash_mismatch(self):
        message, content, path = self.valid(sha256="0" * 64)
        Path(path).write_bytes(content)
        context = self.parse(message)

        with self.assertRaises(adapter.Rejected):
            adapter.inspect_source(context)

    # A21
    def test_A21_replay(self):
        message, _, _ = self.valid()
        context = self.parse(message)

        state = self.root / "state"
        state.mkdir()

        with patch.object(adapter, "STATE_DIR", str(state)):
            marker = adapter.state_path(context["alert_id"])
            adapter.create_state(marker, context)

            with self.assertRaises(FileExistsError):
                adapter.create_state(marker, context)

    # A22
    def test_A22_missing_utility(self):
        with patch.object(
            adapter, "TOOL", str(self.root / "missing-utility")
        ):
            with self.assertRaises(adapter.Rejected):
                adapter.verify_utility()

    # A23
    def test_A23_nonzero_utility(self):
        message, content, path = self.valid()
        Path(path).write_bytes(content)
        context = self.parse(message)

        completed = subprocess.CompletedProcess(
            args=["fake-utility"],
            returncode=9,
            stdout="",
            stderr="controlled failure",
        )

        with (
            patch.object(adapter, "verify_utility"),
            patch.object(adapter.subprocess, "run", return_value=completed),
        ):
            with self.assertRaises(RuntimeError):
                adapter.execute_quarantine(context)

    # A24
    def test_A24_audit_unavailable(self):
        missing = self.root / "missing-parent" / "audit.jsonl"

        with patch.object(adapter, "AUDIT_LOG", str(missing)):
            with self.assertRaises(OSError):
                adapter.open_audit_log()


if __name__ == "__main__":
    unittest.main(verbosity=2)
