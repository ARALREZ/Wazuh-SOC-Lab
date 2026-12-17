# Project 00 — FIM execution addendum (2026-12-17)

## Aborted preflight attempt

The Dashboard-evidence attempt on 2026-12-17 stopped during the read-only configuration preflight with:

```text
PermissionError: [Errno 13] Permission denied: '/var/ossec/etc/ossec.conf'
```

The shell used `set -e`, and the failure occurred before the evidence directory was created and before the CREATE operation. The preflight had already confirmed that `wazuh-agent` was active, the monitored directory existed and was writable by `aralrez`, and the generated test filename did not exist. No file operation or FIM event was generated. This attempt is **ABORTED**, not a failed live FIM test and not a PASS.

## Correct privilege boundary

Run the test as the normal `aralrez` account on `my-agent`. The Agent configuration file is root-readable, so execute only the read-only XML check through `sudo`; keep file operations unprivileged for meaningful Whodata attribution.

```bash
WATCH="/opt/wazuh-fim-lab/watch"

sudo python3 - "$WATCH" <<'PY'
import sys
import xml.etree.ElementTree as ET

watch = sys.argv[1]
root = ET.parse('/var/ossec/etc/ossec.conf').getroot()
matches = [
    element for element in root.findall('.//syscheck/directories')
    if (element.text or '').strip() == watch
    and element.attrib.get('whodata') == 'yes'
]
if not matches:
    raise SystemExit('FAIL: exact monitored path with Whodata not found')
print('[PASS] Exact path monitored with Whodata.')
PY
```

If this read-only check passes, continue with the normal-user test sequence in `docs/07-file-integrity-monitoring-validation.md`. Do not run CREATE/MODIFY/DELETE using `sudo`.

## Current run status

- `wazuh-agent` service: `active` at the attempted preflight.
- Monitored directory `/opt/wazuh-fim-lab/watch`: existed and passed `test -w` for `aralrez`.
- Generated filename: passed `test ! -e` before the XML parsing failure.
- CREATE: not executed.
- MODIFY: not executed.
- DELETE: not executed.
- Manager alerts: not queried for this aborted attempt.
- Dashboard screenshot: not produced.

Generate a fresh TEST_ID for the next run. Do not reuse the unprinted ID from the aborted shell.
