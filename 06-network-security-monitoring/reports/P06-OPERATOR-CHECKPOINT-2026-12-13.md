# Project 06 — Operator Checkpoint

**Date:** 2026-12-13  
**Status:** `IN PROGRESS`  
**Estimated progress:** 33% (planning estimate, not a test result)  
**Repository:** `ARALREZ/Wazuh-SOC-Lab`  
**Project path:** `06-network-security-monitoring/`  
**Hosts:** Fedora, `my-server`, `my-agent`, Kali

> This checkpoint records only the work demonstrated by command output on 2026-12-13. It is not a final report and does not authorize marking Project 06 as `COMPLETE`.

---

## 1. Decisions that must remain in force

### 1.1. Project 06 Rule ID allocation

Project 06 owns **`100062–100069`**. This is the operator's explicit decision and supersedes the older public `main` documentation that reserves `100070–100079` for P06.

| Range | Owner | Current interpretation |
|---|---|---|
| `100050–100061` | Project 05 | Preserve P05 rules and work, including `100061` active on Manager. |
| **`100062–100069`** | **Project 06** | Exclusive P06 range. |
| `100070–100079` | Unassigned / future allocation | Not a P06 reservation. |

Manager audit on 2026-12-13 returned no matches for `100062–100069` under `/var/ossec/etc/rules` and `/var/ossec/etc/decoders`. P05 `100061` was found in `05_host_isolation_test_rules.xml`.

Before deploying P06 rules, repeat a full collision/duplicate-ID audit after preparing the P06 XML. Do not edit P05 `100060/100061` or factory rules under `/var/ossec/ruleset/`.

### 1.2. Response policy

- Existing `firewall-drop` definition and P01/P02 Active Response blocks remain unchanged.
- P06 rules `100062–100068` are alert/enrichment only; no automatic block.
- `100069` is the only candidate P06 Active Response trigger, and only after positive, negative, boundary, source-separation, allow-list, malformed-input and recovery tests pass.
- Required live lifecycle: alert → ADD → actual firewall DROP on `my-agent` → Kali connection blocked → automatic DELETE → DROP removed → Kali connection restored.
- Do not add a P06 Active Response block yet.

---

## 2. Confirmed Manager state (`my-server`)

Manager audit on 2026-12-13 confirmed:

- No active custom ID `100062–100069` was found in `/var/ossec/etc/rules` or `/var/ossec/etc/decoders`.
- P05 rule `100061` exists in `/var/ossec/etc/rules/05_host_isolation_test_rules.xml`.
- `/var/ossec/etc/ossec.conf` defines the `firewall-drop` command.
- Existing Active Response blocks cover P01 IDs `100002`, `100004`, `100005` and P02 IDs `100026`, `100027`.
- No P06 Active Response block exists.

No Manager configuration was changed during this audit.

---

## 3. Confirmed network-interface selection (`my-agent`)

The selected Zeek/Suricata interface is **`enp1s0`**. The decision is evidence-based:

| Check | Observed result | Interpretation |
|---|---|---|
| `ip -br link` | `enp1s0 UP` | Interface is administratively up. |
| `ip -br addr` | `192.168.122.208/24` | Agent address on the lab network. |
| MAC | `52:54:00:c9:dd:a8` | Virtual NIC MAC. |
| `ip route get 192.168.122.112` | `dev enp1s0 src 192.168.122.208` | Route to Kali uses `enp1s0`. |
| `ip route` | `192.168.122.0/24 dev enp1s0`; default via `192.168.122.1` | Lab subnet and default route use this NIC. |
| `ethtool -i enp1s0` | `driver: virtio_net`, `bus-info: 0000:01:00.0` | QEMU/KVM virtual Ethernet adapter. |
| Suricata `af-packet` config | `interface: enp1s0` | Existing Suricata uses the same interface. |

`lo` is loopback (`127.0.0.1/8`, `::1/128`) and is not the interface for Kali-to-Agent traffic.

**Visibility limitation:** Zeek on the Agent's `enp1s0` can observe traffic visible to that VM's virtual NIC. This does not prove visibility into all traffic on the libvirt network or traffic between other VMs.

The observed interface counters were RX errors `0`, RX dropped `31`, TX errors `0`, TX dropped `0`. `RX dropped=31` is a NIC/interface counter and must not be reported as 31 Zeek capture drops. Re-measure counter deltas and compare them with Zeek capture statistics once the sensor is running.

---

## 4. Confirmed Suricata/EVE evidence (`my-agent`)

### 4.1. Existing sensor and live traffic

Earlier live test evidence established Kali `192.168.122.112` → Agent `192.168.122.208:80` returned HTTP `200`, and Suricata recorded a real HTTP event (`GET /`, User-Agent `curl`). This confirms capture for traffic reaching the Agent; it does not prove full-network visibility.

A previous preflight showed Suricata's `af-packet` configuration references `enp1s0`. On the latest service query, `systemctl show suricata` reported `ActiveState=active`, `SubState=running`, with `ExecStart` using `--af-packet`. A separate `pgrep -a suricata` returned no PID, so the current MainPID/FD relationship should be reconfirmed before any future restart; do not assume an old PID is current.

### 4.2. Historical malformed EVE records

The active `/var/log/suricata/eve.json` must not be truncated, rewritten, cleaned or rotated manually as part of this project.

The prior analysis found 12 lines containing NUL-byte prefixes. After isolating the JSON suffix beginning at the first `{`, all 12 suffixes parsed successfully. The cause of the NUL prefixes remains unknown.

### 4.3. Verified analytical snapshot

Evidence directory:

`/var/tmp/p06-preflight-20261213T145109Z/`

| Artifact | Size | SHA-256 |
|---|---:|---|
| `eve.json.snapshot` | 150,154,255 B | `c00e59de4d3bc938cc28b381bddd99745bd9eb1ed5c877c1ff0c2bf8ce3c63a6` |
| `nul-prefix-original-lines.bin` | 23,596 B | `73df9bc139115b34e2ed031c7331355d873d3bbadc62b91f757b9c4aaf8b1437` |
| `nul-prefix-json-suffixes.jsonl` | 3,971 B | `1ca826f3282a193ce48b29a5ae4c7f1a54f6c3823b72f150e7492e304385dec6` |
| `capture-report.json` | 389 B | `c33e40da806c9ad3828a2e97bd58c8ec1b0149f8c945e6082d3ac7cf4c44f540` |

The `SHA256SUMS` manifest was created and all four checks passed. Manifest SHA-256:

`b775f6e717e0c70cc6feae92d3d7293cca750ce2b66b78549fb5f2a2d8b85fab`

The snapshot is a copy of the source prefix up to the byte size measured at the start of the operation. It is not an atomic snapshot of the complete actively growing EVE file. The source file grew by 278 bytes during the operation; this was not treated as corruption or a mismatch.

---

## 5. Confirmed Zeek installation and operator access (`my-agent`)

### 5.1. Minimal package installation

Installed package versions:

| Package | Version | State |
|---|---|---|
| `zeek-9.0-core` | `9.0.2-0` | Installed |
| `zeekctl-9.0` | `9.0.2-0` | Installed |
| `wazuh-agent` | `4.14.10-1` | Installed; held |
| `suricata` | `1:8.0.8-0ubuntu0` | Installed |

The approved APT simulation and actual installation used:

```bash
sudo apt-get install \
  --no-install-recommends \
  --no-upgrade \
  --no-remove \
  zeek-9.0-core=9.0.2-0 \
  zeekctl-9.0=9.0.2-0
```

APT reported `0 upgraded, 2 newly installed, 0 to remove`. The full `zeek-9.0` metapackage was not installed. Postfix was not installed. DBus, Wazuh Agent and Suricata were not upgraded by this operation.

Zeek prefix: `/opt/zeek`. Binaries: `/opt/zeek/bin/zeek`, `/opt/zeek/bin/zeekctl`, `/opt/zeek/bin/zeek-config`. `zeek --version` returned `zeek version 9.0.2` after adding `/opt/zeek/bin` to the current shell's `PATH`.

There is no Zeek systemd unit in the observed unit-file listing. Do not assume Zeek is managed by systemd; the selected control interface is ZeekControl.

### 5.2. Group access

- Group `zeek` exists with GID `984`; no dedicated `zeek` user exists.
- `aralrez` was added with `sudo usermod -aG zeek aralrez`.
- In a shell started with `newgrp zeek`, `id` showed group `zeek` as the active primary group.
- Write checks for `/opt/zeek/etc/node.cfg`, `/opt/zeek/spool` and `/opt/zeek/logs` passed.
- ZeekControl created `/opt/zeek/spool/state.db` (12,288 bytes), owned by `aralrez:zeek`.
- `zeekctl --help` prints the ZeekControl command list but emits `unknown command '--help'`; use `zeekctl` without that flag to display supported commands.

Do not create a new service account or use `chmod 777` as a workaround.

---

## 6. Zeek configuration checkpoint — IMPORTANT: NOT READY TO DEPLOY

### 6.1. Configuration backup

Backup directory:

`/var/backups/p06-zeek-config-20261213T151832Z/`

The backup includes original copies of:

- `node.cfg.original`
- `zeekctl.cfg.original`
- `networks.cfg.original`
- `local.zeek.original`

The SHA-256 checks for all four original files returned `OK`.

### 6.2. Actual current state after the latest Agent output

**Do not claim that the Zeek interface change has been completed.** The latest contents still show:

```ini
[zeek]
type=standalone
host=localhost
interface=eth0
```

`zeekctl nodes` also reports `interface=eth0`. The earlier attempt to edit the file did not change the active interface. In addition, the commented sample `[worker-2]` line currently shows `#interface=enp1s0`; it should be restored to the original commented example `#interface=eth0` when the active section is corrected.

The intended active configuration is:

```ini
[zeek]
type=standalone
host=localhost
interface=enp1s0
```

Only the active standalone interface must change. Do not uncomment or configure the example cluster sections.

### 6.3. JSON and ZeekControl settings

Confirmed on Agent:

- `/opt/zeek/share/zeek/policy/tuning/json-logs.zeek` exists.
- The file contains `redef LogAscii::use_json=T;`.
- `/opt/zeek/share/zeek/site/local.zeek` contains `@load policy/tuning/json-logs` at line 116.
- `/opt/zeek/etc/zeekctl.cfg` has `MailConnectionSummary = 0` and `MailHostUpDown = 0`.
- `zeekctl config` reports both mail options as `False`.
- `zeekctl check` reported `zeek scripts are ok.`

The successful `zeekctl check` did not prove that the configured interface is correct or that live capture works. `zeekctl nodes` still showed `eth0`. JSON output has not yet been confirmed from a real log file.

### 6.4. Capture privileges

`getcap /opt/zeek/bin/zeek` returned no capabilities. The binary is owned by `root:root` and mode `0755`. No Linux capabilities have been added. Do not apply `setcap`, change service privilege settings or start live capture until the capture privilege model has been reviewed and the exact requirement is established.

### 6.5. Zeek deployment status

- Zeek is installed.
- ZeekControl can read its configuration and its script check passed.
- Zeek node status is `stopped`.
- No `zeekctl install`, `zeekctl deploy`, `zeekctl start` or live Zeek capture has been performed.
- No Zeek JSON connection/DNS/HTTP/TLS logs have been evidenced yet.

---

## 7. Fedora repository checkpoint

The user-provided local tree for `06-network-security-monitoring/` currently contains:

```text
06-network-security-monitoring/
├── architecture/
│   └── response-policy.md
├── configs/
│   ├── README.md
│   ├── suricata/
│   └── zeek/
├── evidence/
│   └── README.md
├── README.md
├── reports/
│   └── test-results.md
├── STATUS.md
├── tests/
│   ├── boundary/
│   ├── fixtures/
│   ├── negative/
│   ├── positive/
│   ├── README.md
│   └── regression/
└── wazuh/
    ├── configs/
    ├── decoders/
    ├── README.md
    └── rules/
```

The user-provided tree shows that `architecture/architecture.md`, `architecture/detection-flow.md` and `tests/regression/expected-results.md` are not currently present in this local working tree. Do not recreate or delete them without reviewing the user's intended structure and the relevant Git diff.

The last Fedora Git audit available in this conversation showed:

- branch `main...origin/main`;
- no staged changes;
- `git diff --check` and `git diff --cached --check` clean;
- unrelated working-tree modifications in P03, P05 and P06.

The working tree must be rechecked before staging or committing. Do not use `git add .`, `git reset --hard`, `git clean` or broad stash operations. Preserve P03/P05 changes and local evidence.

Public GitHub `main` is stale relative to the operator's P06 ID decision: its P06 README still describes `PLANNED` and `100070–100079`, and its root registry assigns `100050–100069` to P05. Do not publish until root README/registry and P06 docs have been reconciled with P05 ownership `100050–100061` and P06 ownership `100062–100069`.

---

## 8. Next operational actions — do these in order

### Step 1 — fix only the active Zeek node interface

On `my-agent`, after confirming the backup path still exists:

1. Open `/opt/zeek/etc/node.cfg` with an editor that can save into the group-writable directory (the earlier `sudoedit` refusal is expected under this directory permission model; `sudo nano` was used).
2. In the active `[zeek]` stanza, change `interface=eth0` to `interface=enp1s0`.
3. Restore the commented sample worker line to `#interface=eth0`.
4. Do not touch the other commented cluster examples.
5. Verify both the file and parsed ZeekControl node with `zeekctl nodes`.

Required evidence:

```bash
sed -n '8,12p' /opt/zeek/etc/node.cfg
zeekctl nodes
```

Both must show the active interface as `enp1s0`.

### Step 2 — validate Zeek configuration again

```bash
export PATH="/opt/zeek/bin:$PATH"
zeekctl check
zeekctl nodes
```

A script syntax PASS alone is not enough; confirm interface selection separately.

### Step 3 — review the capture privilege model

Inspect the Suricata service's user, group, capabilities and restrictions, and compare them with the intended ZeekControl execution model. Do not automatically copy Suricata capabilities or use `setcap`. Choose and document the least-privileged supported method before capture.

### Step 4 — test sensor startup only after Steps 1–3 pass

Before `zeekctl deploy`, confirm:

- verified config backup exists;
- `node.cfg` resolves to `enp1s0`;
- `zeekctl check` passes;
- capture privileges are deliberately configured;
- no conflict with the already-running Suricata capture on `enp1s0` has been observed.

Then use ZeekControl and preserve its complete output. Verify the process, status, packet counters and resulting JSON logs. Do not assert live capture from a successful `deploy` alone.

### Step 5 — controlled traffic and evidence

Generate controlled traffic from Kali to the Agent only after Zeek is running. Verify fresh events in Zeek logs and parse representative records with `python3`/`json.loads`. Record actual log paths, fields, timestamps and SHA-256. Test DNS, HTTP and TLS separately; do not assume every log type will be generated by every test.

### Step 6 — Wazuh collection and detection

Only after source logs are stable:

- measure event volume and select EVE event types;
- confirm Zeek JSON paths and permissions;
- back up Agent `/var/ossec/etc/ossec.conf`;
- add narrowly scoped JSON `<localfile>` blocks;
- confirm Agent-to-Manager receipt;
- test native decoders using actual sample records;
- design and test rules `100062–100069`.

Keep Active Response disabled until the single approved trigger `100069` passes the full safety and recovery gates.

---

## 9. Prohibited / deferred actions

- Do not use P06 rule IDs `100070–100079`.
- Do not modify P05 `100060/100061` or unrelated P03/P05 working-tree changes.
- Do not edit factory Wazuh rules under `/var/ossec/ruleset/`.
- Do not modify, truncate, rotate manually or clean the active Suricata `eve.json`.
- Do not restart Suricata without a concrete reason and evidence-preservation plan.
- Do not install the Zeek metapackage or MTA merely to satisfy optional recommendations.
- Do not run broad `apt upgrade` or remove packages.
- Do not run `zeekctl deploy/start` until the active interface and capture permissions are verified.
- Do not grant capabilities or run Zeek as root without a documented technical reason.
- Do not add all EVE event types to Wazuh without volume measurement and selection.
- Do not create custom Wazuh decoders before proving native decoding is insufficient.
- Do not enable P06 Active Response for `100062–100068`.
- Do not activate `100069` before allow-list, malformed-input, source-separation and recovery tests pass.
- Do not block Manager, Agent, VM gateway, Fedora administration host or trusted sources.
- Do not use `git add .`, `git reset --hard`, `git clean` or mass stash.
- Do not mark Project 06 `COMPLETE` before live source-to-Manager validation and full ADD/DROP/blocked/DELETE/recovery evidence exist.

---

## 10. Acceptance criteria for Project 06 completion

Project 06 is complete only when all of the following are evidenced:

1. Suricata and Zeek capture controlled traffic on the intended Agent interface.
2. Real source events are emitted in the documented format and schema.
3. The selected Suricata and Zeek events reach Wazuh Agent and Manager.
4. Actual raw events are parsed and mapped; source/destination fields and correlation keys are proven.
5. Rules `100062–100069` pass positive, negative, boundary, out-of-window, source-separation and malformed-data tests.
6. Trusted-source allow-list behaviour is proven.
7. `100069` alone triggers the P06 Active Response.
8. The live response proves ADD, actual firewall DROP, blocked Kali connection, automatic DELETE and restored Kali connection.
9. Manager-Agent communications remain operational throughout containment.
10. Evidence is sanitized, hashed, registered and reproducible.
11. Root README, P05/P06 Rule ID registry, P06 README, STATUS, test report and evidence register agree.
12. Final Git diff is reviewed by path; P03/P05 changes and secrets are preserved/excluded appropriately.

Until then, Project 06 remains `IN PROGRESS`.
