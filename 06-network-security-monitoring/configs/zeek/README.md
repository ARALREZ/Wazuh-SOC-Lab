# Project 06 — Zeek Sensor

**Status:** `CONFIGURATION IN PROGRESS`  
**Last updated:** 2026-12-13  
**Zeek version:** `9.0.2`  
**ZeekControl version:** `2.6.0-67`  
**Runtime host:** `my-agent` (`192.168.122.208`)  
**Repository owner:** Project 06 — Network Security Monitoring & Intrusion Detection

> This document records the observed lab state and the intended configuration. It does not claim that Zeek is deployed or capturing traffic. The active `node.cfg` was still set to `eth0` in the latest evidence; it must be changed to `enp1s0` and re-validated before deployment.

## 1. Purpose and scope

Zeek is the protocol-metadata sensor in Project 06. It complements Suricata rather than replacing it:

- **Suricata** provides signature-/rule-oriented IDS events and EVE JSON telemetry.
- **Zeek** records protocol and connection metadata, for example connection, DNS, HTTP and TLS/SSL activity.
- **Wazuh** will later collect a selected subset of these records, decode/map fields and apply Project 06 rules `100062–100069`.

The sensor runs on `my-agent`. Its capture scope is limited to packets delivered to the Agent VM's selected virtual NIC. This does **not** prove visibility into all traffic on the libvirt bridge or the whole VM subnet. Full-segment visibility would require a deliberately configured mirror/TAP or another sensor placement that receives that traffic.

## 2. Lab interface: why `enp1s0`

The interface was selected from observed addressing and routing, not from the example `eth0` value shipped in `node.cfg`.

| Observation | Verified value | Interpretation |
|---|---|---|
| `lo` | `127.0.0.1/8`, `::1/128` | Loopback; not the Kali-to-Agent capture interface |
| `enp1s0` | `192.168.122.208/24` | Agent's active VM Ethernet interface |
| MAC | `52:54:00:c9:dd:a8` | Virtual NIC MAC observed on Agent |
| Driver | `virtio_net` | QEMU/KVM virtual Ethernet driver |
| Route to Kali | `192.168.122.112 dev enp1s0 src 192.168.122.208` | Linux routes Kali traffic through `enp1s0` |
| Default gateway | `192.168.122.1 dev enp1s0` | Default route also uses `enp1s0` |
| Suricata AF_PACKET | `interface: enp1s0` | Existing Suricata capture uses the same interface |

### Repeatable interface-discovery procedure

Run on `my-agent`:

```bash
# 1. Enumerate link devices and their administrative/link state.
ip -br link

# 2. See IPv4/IPv6 addresses assigned to each device.
ip -br addr

# 3. Ask the kernel which interface/source address it will use for Kali.
ip route get 192.168.122.112

# 4. Inspect the routing table and default gateway.
ip route

# 5. Confirm the virtual/physical driver, if ethtool is installed.
sudo ethtool -i enp1s0

# 6. Inspect interface counters; record before/after deltas during tests.
ip -s link show dev enp1s0
```

Selection rule: choose the interface confirmed by the route to the test source and by the actual traffic path. Do not assume names such as `eth0`, `ens33` or `enp1s0` are portable between hosts. `UP` means administratively enabled; it does not, by itself, prove packet visibility.

The observed RX `dropped` counter was `31` at one measurement, with RX errors `0`. This is an interface counter, not proof that Zeek dropped 31 packets. Capture-loss analysis must use before/after counter deltas and Zeek capture statistics during a controlled test.

## 3. Installation decision and installed packages

The full `zeek-9.0` meta-package was not selected. Its dependency set included developer/tooling components, and `zeekctl-9.0` recommends a `mail-transport-agent`; the earlier full simulation proposed Postfix and DBus package upgrades.

A minimal runtime simulation was reviewed and then installed with exact versions and restrictive APT flags:

```bash
sudo apt-get -s --no-install-recommends --no-upgrade --no-remove install \
  zeek-9.0-core=9.0.2-0 \
  zeekctl-9.0=9.0.2-0

sudo apt-get install \
  --no-install-recommends \
  --no-upgrade \
  --no-remove \
  zeek-9.0-core=9.0.2-0 \
  zeekctl-9.0=9.0.2-0
```

Observed installation result: **2 new packages, 0 upgraded, 0 removed**. Postfix was not installed. The Wazuh Agent remained held at `4.14.10-1`; Suricata remained at `1:8.0.8-0ubuntu0`.

Package binaries and configuration are under `/opt/zeek`:

- `/opt/zeek/bin/zeek`
- `/opt/zeek/bin/zeekctl`
- `/opt/zeek/bin/zeek-config`
- `/opt/zeek/etc/node.cfg`
- `/opt/zeek/etc/zeekctl.cfg`
- `/opt/zeek/share/zeek/site/local.zeek`
- `/opt/zeek/share/zeek/policy/tuning/json-logs.zeek`

The shell PATH used during the lab session:

```bash
export PATH="/opt/zeek/bin:$PATH"
hash -r
zeek --version
zeek-config --prefix
```

Expected observed values: `zeek version 9.0.2` and prefix `/opt/zeek`. The PATH export is session-local; no persistent shell startup file was changed as part of this checkpoint.

## 4. ZeekControl account and filesystem access

The package provided the `zeek` group (`GID 984`) but no dedicated `zeek` user. The operator account `aralrez` was added to the group using append semantics:

```bash
sudo usermod -aG zeek aralrez
newgrp zeek
id
```

Observed effective shell identity after `newgrp`:

- UID `1000` (`aralrez`)
- active primary group `zeek` (`GID 984`)
- original supplementary groups retained

Write checks passed for:

- `/opt/zeek/etc/node.cfg`
- `/opt/zeek/spool`
- `/opt/zeek/logs`

The ZeekControl state database was then created at `/opt/zeek/spool/state.db`, owned by `aralrez:zeek`. Do not replace these permissions with `chmod 777`, and do not recursively change ownership of `/opt/zeek` without a demonstrated requirement.

A configuration backup was created on the Agent:

```text
/var/backups/p06-zeek-config-20261213T151832Z/
```

It contains original copies of `node.cfg`, `zeekctl.cfg`, `networks.cfg` and `local.zeek`, with a `SHA256SUMS` file. Verification returned `OK` for all four originals.

## 5. Configuration files and observed state

### 5.1 `node.cfg` — capture node and interface

Live file: `/opt/zeek/etc/node.cfg`  
Reference template: [`node.cfg.example`](node.cfg.example)

The intended single-node configuration for this lab is:

```ini
[zeek]
type=standalone
host=localhost
interface=enp1s0
```

**Observed state at the latest checkpoint:** the active section still contained `interface=eth0`, and `zeekctl nodes` also reported `interface=eth0`. The earlier manual edit did not change the active line. The commented example `worker-2` had a separate `#interface=enp1s0` line; commented examples are inactive and must not be mistaken for the active capture setting.

Do not deploy until the active node reports `interface=enp1s0`:

```bash
# Inspect the active configuration.
grep -n -A4 '^\[zeek\]' /opt/zeek/etc/node.cfg

# ZeekControl's parsed view must report interface=enp1s0.
zeekctl nodes

# Validate policy/configuration syntax.
zeekctl check
```

`zeekctl check` reported `zeek scripts are ok.` but this alone did not catch the wrong interface value. Always inspect `zeekctl nodes` as a separate assertion.

### 5.2 `local.zeek` — JSON output

Live file: `/opt/zeek/share/zeek/site/local.zeek`  
Reference fragment: [`local.zeek.example`](local.zeek.example)

The following line was added and verified present at line 116:

```zeek
@load policy/tuning/json-logs
```

The policy file exists at `/opt/zeek/share/zeek/policy/tuning/json-logs.zeek` and sets `LogAscii::use_json=T`. This requests JSON output for Zeek's ASCII log writer. It does **not** prove that live JSON records have been generated; that requires a running sensor and inspection of fresh files.

JSON logs are more straightforward to integrate with downstream JSON consumers, but their field names add storage overhead. Do not automatically ingest every Zeek log into Wazuh. Select log types only after measuring usefulness and event volume.

### 5.3 `zeekctl.cfg` — mail notification settings

Live file: `/opt/zeek/etc/zeekctl.cfg`  
Reference fragment: [`zeekctl.cfg.example`](zeekctl.cfg.example)

These settings were changed and verified through `zeekctl config`:

```ini
MailConnectionSummary = 0
MailHostUpDown = 0
```

Effective values reported by ZeekControl: `mailconnectionsummary = False` and `mailhostupdown = False`. This is intentional because no mail transport agent was installed.

### 5.4 `networks.cfg`

The original file was backed up and inspected. No Project 06 network override has been applied. ZeekControl currently reports `privateaddressspaceislocal = 1`, so private address space is treated as local by default. Do not add a duplicate network entry without a specific detection requirement and evidence.

## 6. Validation commands and expected meaning

Run as the `aralrez` account with the `zeek` group active and `/opt/zeek/bin` on PATH:

```bash
zeek --version
zeek-config --prefix
zeekctl config
zeekctl nodes
zeekctl check
zeekctl status
```

Interpretation:

- `zeek --version`: installed binary version.
- `zeek-config --prefix`: installation prefix.
- `zeekctl config`: effective ZeekControl settings, including mail flags and log/spool paths.
- `zeekctl nodes`: parsed topology and interface; explicitly check for `enp1s0`.
- `zeekctl check`: configuration/script validation; not proof of live packet capture.
- `zeekctl status`: whether a node is actually running.

`zeekctl --help` is not accepted as a conventional help option by this packaged ZeekControl version; it printed `unknown command '--help'` and then its command list. Use `zeekctl` for the interactive prompt and enter `help`, or run supported commands such as `zeekctl check` directly.

## 7. Capture permissions — decision is still open

Observed:

- `/opt/zeek/bin/zeek` is `root:root`, mode `0755`.
- `getcap /opt/zeek/bin/zeek` returned no file capabilities.
- Suricata is managed by systemd and is launched with `--user suricata --group suricata`; its service has its own capability boundary.
- No Zeek service unit was found in the initial `systemctl list-unit-files` check.

Do not blindly copy Suricata's capability setup to Zeek. First inspect whether the installed Zeek build provides AF_PACKET and decide which packet source will be used:

```bash
zeek -N Zeek::AF_Packet
```

If the plugin is available, consult the Zeek AF_PACKET documentation for its interface syntax and privilege requirements. The documented AF_PACKET path generally requires `CAP_NET_RAW` and `CAP_NET_ADMIN`. File capabilities are one possible model, but they grant privileges whenever that executable is run; a narrowly scoped service capability model may be preferable. No `setcap` command has been applied in this project checkpoint.

Do not run Zeek as root merely to bypass an unexplained permission problem. Do not add capabilities until the exact capture method and security boundary have been selected.

## 8. First-deployment acceptance gates

Before the first `zeekctl deploy`, all of the following must be true:

- [ ] `zeekctl nodes` reports `interface=enp1s0` for the active standalone node.
- [ ] `zeekctl check` succeeds.
- [ ] JSON policy is present exactly once in `local.zeek`.
- [ ] Effective mail notification settings are `False`.
- [ ] Capture method and required privileges are documented and verified.
- [ ] A pre-deployment backup of the current live configuration is retained.
- [ ] Suricata remains active and its configuration is not changed by the Zeek deployment.

After deployment, validate separately:

1. `zeekctl status` reports the standalone node running.
2. Zeek process command line shows the intended interface/packet source.
3. Fresh files appear under `/opt/zeek/logs/current/`.
4. New records are valid JSON, one record per line.
5. Controlled Kali-to-Agent test traffic appears with expected addresses and ports.
6. Zeek capture statistics and Linux interface counter deltas are recorded.
7. Suricata continues generating its own EVE events.

A running process alone is not proof of successful capture. A log file existing without fresh test-correlated records is not proof either.

## 9. Controlled validation examples — run only after deployment

On `my-agent`, observe fresh Zeek logs:

```bash
sudo find /opt/zeek/logs/current -maxdepth 1 -type f -printf '%f %s bytes\n' | sort
sudo tail -n 5 /opt/zeek/logs/current/conn.log
sudo tail -n 5 /opt/zeek/logs/current/dns.log
sudo tail -n 5 /opt/zeek/logs/current/http.log
sudo tail -n 5 /opt/zeek/logs/current/ssl.log
```

Validate a JSONL file (example: `conn.log`):

```bash
python3 - <<'PY'
import json
from pathlib import Path

path = Path('/opt/zeek/logs/current/conn.log')
count = 0
with path.open(encoding='utf-8') as stream:
    for number, line in enumerate(stream, 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            raise SystemExit(f'{path}:{number}: invalid JSON: {exc}')
        if not isinstance(record, dict):
            raise SystemExit(f'{path}:{number}: expected JSON object')
        count += 1
print(f'PASS: {count} JSON objects validated in {path}')
PY
```

From Kali, use only the authorised lab Agent target and benign traffic first. The exact test sequence will be recorded in the Project 06 test plan after live capture has been validated. Do not scan unrelated networks.

## 10. Wazuh integration — not yet configured

No Zeek `localfile` collection block has been added to the Wazuh Agent at this checkpoint. The next integration phase must:

1. Confirm real log paths and JSON schemas from a live Zeek run.
2. Measure record volume and choose a minimal useful subset (initial candidates: `conn`, `dns`, `http`, `ssl`).
3. Check Agent read permissions for each selected file.
4. Back up `/var/ossec/etc/ossec.conf` before adding only the necessary `<localfile>` blocks with `log_format` `json`.
5. Validate XML and Agent logs.
6. Confirm fresh Zeek records arrive at the Manager and appear in `archives`/alerts as appropriate.
7. Test actual decoded fields with `wazuh-logtest` before authoring custom rules.

Custom Project 06 rule ownership is `100062–100069`. No P06 rules or Active Response configuration are installed yet. Only a later high-confidence rule `100069` may be considered for a temporary lab response, after all negative, boundary, allow-list and recovery gates pass.

## 11. Safety and rollback

Do not:

- install the full `zeek-9.0` meta-package without reviewing its package plan;
- install Postfix or perform a general APT upgrade as part of Zeek setup;
- change or restart Suricata without a separate evidence-based reason;
- edit Wazuh Manager/Agent configuration before confirming Zeek's real log schema;
- enable Active Response for `100062–100068`;
- set broad file permissions (`777`) or recursively alter `/opt/zeek` ownership;
- set executable capabilities without documenting why, scope and rollback;
- assume the Agent NIC sees all libvirt subnet traffic;
- claim `COMPLETE` based only on package installation or `zeekctl check`.

For rollback of a Zeek configuration file, use the verified backup directory and restore only the specific file that is being reverted. Do not restore the entire directory over later changes. Example for `node.cfg` (confirm the intended backup path first):

```bash
sudo cp -a \
  /var/backups/p06-zeek-config-20261213T151832Z/node.cfg.original \
  /opt/zeek/etc/node.cfg
```

This restores the pre-Project-06-edit version, which contains the package default `interface=eth0`; it is a rollback example, not the desired final configuration.

## 12. References

- Zeek 9 Quick Start: https://docs.zeek.org/en/current/quickstart.html
- Zeek 9 ZeekControl tutorial: https://docs.zeek.org/en/current/tutorial/invoking-zeekctl.html
- Zeek 9 JSON logs: https://docs.zeek.org/en/current/tutorial/logs.html
- Zeek logging framework: https://docs.zeek.org/en/current/frameworks/logging.html
- Zeek cluster setup / AF_PACKET: https://docs.zeek.org/en/current/cluster-setup.html
- Zeek security considerations: https://docs.zeek.org/en/current/security-considerations.html


---

## Operational update — 16.12.2026

This dated addendum supersedes earlier planning statements that Wazuh integration was not configured. See `P06-ZEEK-WAZUH-INTEGRATION-ADDENDUM-2026-12-16.md` for the verified runtime state and evidence boundary.

# P06 Zeek–Wazuh integration — operational addendum

**Date:** 16.12.2026
**Purpose:** supersede earlier planning text in the Zeek configuration guide that described Wazuh integration as not yet configured.

## Confirmed runtime state

- Zeek 9.0.2 ran on `my-agent` using `enp1s0`.
- Zeek wrote connection records to `/opt/zeek/spool/zeek/conn.log`.
- During the operator check, Wazuh Logcollector had an open file descriptor for this file.
- Wazuh Manager archives showed a JSON-decoded Zeek event with location `/opt/zeek/logs/current/conn.log` during the temporary archive diagnostic.
- The local Agent `ossec.conf` did not show a matching `localfile` entry in the inspected excerpt. Searching the `default` shared-group directory also did not find the path. The exact source of the active collection setting was not established; do not infer it.
- Do not add a duplicate `localfile` entry while Logcollector already monitors the active Zeek file.

## Wazuh rule mapping

- `100065`: Zeek DNS NXDOMAIN helper, `no_log`.
- `100066`: DNS NXDOMAIN burst, 8 events / 120 seconds.
- `100067`: Zeek HTTP 404 helper, `no_log`.
- `100068`: HTTP 404 URI enumeration, 8 distinct URI values / 120 seconds.
- `100070`: Zeek SSH connection helper, level 1, `no_log`.

Native JSON decoding is in use. The experimental `source-ip-alias.xml` decoder remains outside the active decoder directory and must not be restored.

## Evidence boundary

The Logcollector file descriptor and successful Zeek-derived detections establish active collection. They do not identify the precise configuration distribution source. Preserve that distinction in future documentation.
