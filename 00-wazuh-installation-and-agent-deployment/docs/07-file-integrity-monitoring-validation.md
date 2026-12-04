
# File Integrity Monitoring (FIM) Validation


## Current deployment and closeout result — 2026-12-04

**Current monitored path:** `/opt/wazuh-fim-lab/watch`
**Accepted test ID:** `p00-fim-live-20261204T091554Z`
**Agent:** `001` (`my-agent`)
**Mode:** Whodata / real-time
**Observed Manager rule:** `100030` (Project 03)

The active Agent configuration was inspected on 2026-12-04. The existing
FIM entry for `/opt/wazuh-fim-lab/watch` enables `check_all`, `whodata` and
`report_changes`. The existing Whodata configuration uses the Audit provider
with `restart_audit=yes` and `startup_healthcheck=yes`. Agent logs confirmed
that real-time FIM and the Whodata engine started.

The legacy procedure below describes the earlier `/var/tmp/wazuh-fim-lab`
path and is retained as historical documentation only. **Do not use that
legacy path as the current Project 00 monitored directory.** Do not create a
second `<syscheck>` section, replace the complete `ossec.conf`, or modify
Project 03 demonstration files.

### Accepted live result

| Event | Manager event | Manager UTC timestamp | Rule | Result |
|---|---|---|---:|---|
| CREATE | `added` | `2026-12-04T09:15:54.868+0000` | 100030 | PASS |
| MODIFY | `modified` | `2026-12-04T09:17:25.630+0000` | 100030 | PASS |
| DELETE | `deleted` | `2026-12-04T09:23:53.350+0000` | 100030 | PASS |

The operator confirmed that all three events were visible in Wazuh Dashboard.
A Dashboard screenshot was not archived. Manager alert records and Agent
operation data are archived under
`../evidence/fim-live-2026-12-04/`.

### Safe procedure for a future live run

Use a new unique filename in the current monitored directory. Perform the
operations in separate phases. In particular, **verify the MODIFY alert on
the Manager before performing DELETE**.

On the Agent:

```bash
RUN_ID="p00-fim-live-$(date -u +%Y%m%dT%H%M%SZ)"
FILE="/opt/wazuh-fim-lab/watch/${RUN_ID}.txt"

if [ -e "$FILE" ]; then
  echo "STOP: file already exists: $FILE"
  exit 1
fi

printf 'PROJECT=00\nOPERATION=CREATE\n' > "$FILE"
stat "$FILE"
sha256sum "$FILE"

printf 'OPERATION=MODIFY\nCONTENT=FIM validation update\n' >> "$FILE"
stat "$FILE"
sha256sum "$FILE"
```

On the Manager, inspect the exact path before deletion:

```bash
FILE="/opt/wazuh-fim-lab/watch/REPLACE_WITH_EXACT_RUN_FILENAME.txt"
sudo grep -F "$FILE" /var/ossec/logs/alerts/alerts.json | tail -n 20
```

Confirm an event with `syscheck.event=modified`, Agent `001`, the exact path
and the expected new checksum. Only then return to the Agent and run:

```bash
rm -- "$FILE"
test ! -e "$FILE"
echo "DELETE_RESULT=PASS"
```

After deletion, verify `syscheck.event=deleted` on the Manager and check all
three events in Dashboard. Do not use `wazuh-logtest` as evidence of live FIM.


## Objective

Validate real-time File Integrity Monitoring on the Ubuntu endpoint using Wazuh Syscheck.

The test covers:

1. File creation.
2. File modification.
3. File deletion.
4. Integrity checksum changes.
5. Alert generation on the Wazuh Manager.

## Lab environment

| Component | Value |
|---|---|
| Manager | my-server |
| Agent | my-agent |
| Agent ID | 001 |
| Wazuh version | 4.14.10 |
| Monitored directory | `/var/tmp/wazuh-fim-lab` |
| Monitoring mode | Real-time |

## Preconditions

On `my-agent`:

```bash
sudo systemctl is-active wazuh-agent

sudo grep -n -A35 -B3 '<syscheck>' \
  /var/ossec/etc/ossec.conf
```

Confirm that the test directory does not already have an unintended monitoring configuration.

Do not create a second `<syscheck>` section.

## Configure the test directory

Create the directory before restarting the agent:

```bash
sudo install -d -m 0755 /var/tmp/wazuh-fim-lab
```

Back up the existing configuration:

```bash
sudo cp -a /var/ossec/etc/ossec.conf \
  "/var/ossec/etc/ossec.conf.bak.$(date +%F-%H%M%S)"
```

Add the following entry inside the existing `<syscheck>` section:

```xml
<directories check_all="yes" realtime="yes">/var/tmp/wazuh-fim-lab</directories>
```

Restart the agent:

```bash
sudo systemctl restart wazuh-agent

sudo systemctl is-active wazuh-agent
```

Verify real-time monitoring:

```bash
sudo grep -Ei 'real.time|syscheck|error|invalid' \
  /var/ossec/logs/ossec.log | tail -n 20
```

Expected messages include:

- Directory set for real-time monitoring.
- Real-time file integrity monitoring started.

## Perform controlled file operations

Create the test file:

```bash
echo "FIM test baseline" | sudo tee \
  /var/tmp/wazuh-fim-lab/fim-test.txt
```

Wait five seconds and modify it:

```bash
sleep 5

echo "FIM test modified" | sudo tee -a \
  /var/tmp/wazuh-fim-lab/fim-test.txt
```

Wait five seconds and delete it:

```bash
sleep 5

sudo rm /var/tmp/wazuh-fim-lab/fim-test.txt
```

Wait for alert generation:

```bash
sleep 5
```

## Verify alerts on the Wazuh Manager

Run on `my-server`:

```bash
sudo grep -F \
  '/var/tmp/wazuh-fim-lab/fim-test.txt' \
  /var/ossec/logs/alerts/alerts.json | tail -n 10
```

Expected detections:

| Operation | Rule ID | Level |
|---|---:|---:|
| File added | 554 | 5 |
| Integrity checksum changed | 550 | 7 |
| File deleted | 553 | 7 |

## Dashboard verification

In the Wazuh Dashboard:

1. Filter events for agent `my-agent`.
2. Search for `/var/tmp/wazuh-fim-lab/fim-test.txt`.
3. Confirm the creation, modification, and deletion alerts.

Record Dashboard verification separately from Manager-side alert generation.

## Cleanup

After collecting evidence, remove the test directory entry from the existing `<syscheck>` section.

Back up the configuration before editing it.

Restart the agent:

```bash
sudo systemctl restart wazuh-agent
sudo systemctl is-active wazuh-agent
```

Remove the empty test directory:

```bash
sudo rmdir /var/tmp/wazuh-fim-lab
```

## Pass criteria

- Agent remains active after the configuration change.
- Real-time FIM monitoring starts successfully.
- File creation produces a FIM alert.
- File modification produces an integrity checksum alert.
- File deletion produces a FIM alert.
- Events are attributed to `my-agent`.
- Dashboard visibility is separately verified and documented.
- Temporary monitoring configuration and test files are removed after validation.

## Evidence

See:

`../../evidence/fim-validation-2026-11-10.md`
