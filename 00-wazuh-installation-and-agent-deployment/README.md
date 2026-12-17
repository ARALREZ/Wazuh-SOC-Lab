# 00 – Wazuh Installation and Agent Deployment

This project is the source of truth for the Wazuh SOC Lab baseline: deployment topology, component versions, agent enrollment, package protection, service health and initial telemetry ingestion. Attack-specific detection and Active Response validation belongs in the relevant scenario projects.

## Lab topology

| Host | Role | Operating system | IP address |
|---|---|---|---|
| `my-server` | Wazuh Manager, Indexer, Dashboard | Ubuntu 24.04.5 LTS | `192.168.122.178` |
| `my-agent` | Wazuh Agent; monitored endpoint | Ubuntu 24.04.5 LTS | `192.168.122.208` |
| `kali` | Authorized lab test client | Kali Linux | `192.168.122.112` |
| `fedora` | Administration workstation | Fedora | `172.16.62.231` (observed) |
| libvirt host-side/gateway address | Network-side source seen by lab VMs in selected tests | — | `192.168.122.1` |

Do not confuse the Fedora workstation address `172.16.62.231` with `192.168.122.1`, which is the source address observed from the VM network in selected lab scenarios.

The server also runs a separate Tracecat/Temporal Docker stack. It is outside the scope of this project and must not be removed or pruned as part of Wazuh maintenance.

## Deployed versions

| Component | Host | Verified version on 2026-11-21 |
|---|---|---:|
| Wazuh Manager | `my-server` | `4.14.10-1` |
| Wazuh Indexer | `my-server` | `4.14.10-1` |
| Wazuh Dashboard | `my-server` | `4.14.10-1` |
| Filebeat | `my-server` | `7.10.2-2` |
| Wazuh Agent | `my-agent` | `4.14.10-1` |

Filebeat uses a separate version scheme. The three central Wazuh components were verified to match exactly. The Manager and Agent were verified at the same release for this lab baseline.

## Baseline validation — 2026-11-21

The deployment baseline was rechecked on both VMs:

- Manager, Indexer, Dashboard and Filebeat services were `active` and `enabled`.
- Agent service was `active` and `enabled`.
- Manager reported Agent `001` (`my-agent`) as `Active`.
- Expected service ports were listening: 443, 1514, 1515 and 55000; Indexer ports 9200 and 9300 were bound to loopback.
- TCP connectivity from the Agent to Manager port 1514 succeeded.
- Package holds and the disabled Wazuh APT source were confirmed on both VMs.
- The version verification script passed on the Manager and Agent.
- A single controlled SSH authentication attempt from Kali was visible first in the Agent journal and then in Manager alert data. The observed built-in rules were 5710 and 5503.

The SSH smoke test validates telemetry ingestion only. It does not validate custom Project 01 detection thresholds, correlation or Active Response. See [STATUS.md](STATUS.md), [the test report](reports/test-results.md) and [the sanitized SSH evidence](evidence/ssh-event-ingestion-2026-11-21.md).

The historical FIM test from 2026-11-10 confirmed Manager-side alert generation only; Dashboard visibility was not verified in that evidence. On 2026-11-21, the current Syscheck and Whodata processes were observed running, but no new end-to-end FIM file-operation test was claimed. See [the historical FIM evidence](evidence/fim-validation-2026-11-10.md).

## Project contents

- `docs/` – deployment procedure, version policy, enrollment and validation guides.
- `config/` – safe configuration references and examples. Do not store credentials or private keys here.
- `scripts/` – repeatable package-hold and installed-version verification helpers.
- `tests/` – deployment, enrollment, SSH event-ingestion and baseline FIM procedures.
- `evidence/` – sanitized test evidence and evidence register.
- `reports/` – validation reports and test results.

## Safety notes

1. Keep all attack simulation inside this isolated lab and only against systems you own or are authorized to test.
2. Do not commit passwords, API keys, agent enrollment keys, private certificates, `client.keys`, or unredacted credential files.
3. Do not run broad Docker cleanup commands on `my-server`; the Tracecat stack and its volumes are intentionally preserved.
4. Keep the Wazuh central components on exactly the same release version. Keep the Agent at the same version as the Manager for this lab. Wazuh compatibility permits a Manager newer than an Agent, but not an older Manager.
5. Package holds and the disabled Wazuh APT source prevent routine package upgrades. They do not replace a planned, coordinated upgrade procedure.
6. Treat Project 00 as the infrastructure baseline. Custom detection logic and Active Response acceptance tests remain in their scenario projects.
## Historical validation — 2026-12-04

The Project 00 closeout validation was completed on 2026-12-04.

### Baseline and checker validation

- Manager baseline checker: 26 PASS, 0 WARN, 0 FAIL (observed during the
  2026-12-04 Manager validation session).
- Agent baseline checker: 20 PASS, 0 WARN, 0 FAIL.
- A fresh Agent regression run after the process-detection correction also
  returned 20 PASS, 0 WARN, 0 FAIL.
- Agent `001` was Active and connected to Manager `192.168.122.178:1514/TCP`.
- Updated `scripts/verify-baseline.sh` SHA256:
  `9bbab339842044959af33b441770fd51957b72fd90a58b74a1bba446c98d158c`.

The corrected process checks use `pgrep -f -x` against the full executable
path `/var/ossec/bin/<process>`, including `wazuh-logcollector`.

### Live FIM — CREATE, MODIFY and DELETE

Test ID: `p00-fim-live-20261204T091554Z`
Agent: `001` (`my-agent`)
Monitored path: `/opt/wazuh-fim-lab/watch/p00-fim-live-20261204T091554Z.txt`

All three operations were performed on the Agent. The Manager received
`added`, `modified` and `deleted` events under rule `100030` (level 5).
The operator confirmed that all three events were visible in Wazuh Dashboard.
Rule `100030` belongs to Project 03; Project 03 rules and configuration were
not modified as part of this validation.

Evidence:
- [Live FIM manifest](evidence/fim-live-2026-12-04/evidence-manifest.md)
- [Agent operation record](evidence/fim-live-2026-12-04/agent-fim-operations.md)
- [Manager alert records](evidence/fim-live-2026-12-04/manager-fim-events.jsonl)
- [Dashboard verification](evidence/fim-live-2026-12-04/dashboard-verification.md)

**Evidence limitation:** Dashboard visibility was operator-confirmed, but a
Dashboard screenshot was not saved in this evidence directory. A later
repeat run (`p00-fim-live-20261204T094406Z`) is excluded from the accepted
FIM evidence because the DELETE was performed before separately confirming
the Manager MODIFY alert; its records were not archived.

### Backup and staged restore

A backup and staged restore test was performed for
`/var/ossec/etc/local_internal_options.conf`. The original, backup and
restored test copy had the same SHA256:

`73252a6f47fff93d8ce62ca70a8f9196a216d5e09dc2228758fcf0b0ac77133f`

The restore was performed into a separate test directory. The active
configuration was not overwritten, `wazuh-manager` remained active, and no
service restart was performed. See
[backup/restore evidence](evidence/backup-restore-2026-12-04/evidence-manifest.md).

Historical baseline evidence dated 2026-11-21 and historical FIM evidence
dated 2026-11-10 are retained and should be read as historical snapshots,
not as the latest validation result.


## Latest validation — 2026-12-17

### Live FIM — CREATE, MODIFY and DELETE

Test ID: `p00-fim-dashboard-20261217T083700Z`

- Agent: `001` / `my-agent` / `192.168.122.208`.
- Manager: `my-server` / `192.168.122.178`.
- Monitored path: `/opt/wazuh-fim-lab/watch/p00-fim-dashboard-20261217T083700Z.txt`.
- Detection rule: `100030`.
- FIM mode: Whodata.
- CREATE: `added`, 08:37:03 UTC.
- MODIFY: `modified`, 08:37:08 UTC.
- DELETE: `deleted`, 08:43:29 UTC.

All three Manager events were retained in JSONL. Manager evidence
validation returned PASS, and the Agent-side deletion verification
confirmed that the test file no longer existed.

Evidence: [FIM evidence package](evidence/fim-live-2026-12-17/).

Dashboard screenshots were intentionally excluded. The retained
evidence establishes Manager-side alert generation, not authenticated
visual Dashboard verification.

### Active configuration restore

Test ID: `p00-active-restore-20261217T081707Z`

The active configuration file was backed up, modified using a
temporary comment canary, restored to its original path and verified.

Original, Manager staging and Fedora destination log SHA256:

`004cb1acce29a82cebefd4f87bb0032a9c17b6d1a7eea3380aae73219c709d90`

Manager restart and Agent 001 reconnection passed.

**Limitation:** the target file contained comments only. This validates
active-path restoration and service recovery, not recovery of a changed
functional tuning directive.

Evidence: [Active Restore package](evidence/active-restore-2026-12-17/).

### Indexer, Dashboard and API health

The authenticated Indexer checks returned cluster status `green`,
120 active primary shards and zero unassigned shards.

The Wazuh API was bound to `127.0.0.1:55000`. Local unauthenticated
access returned HTTP 401, while direct Fedora access was refused.
Dashboard HTTPS returned HTTP 302.

HTTP 302 is evidence of endpoint reachability only. Authenticated
Dashboard UI and Wazuh API plugin health are not claimed as verified.

Evidence:
- [Indexer and Dashboard health](evidence/indexer-dashboard-health-2026-12-17/).
- [API exposure verification](evidence/network-hardening-2026-12-17/).
- [Infrastructure health report](reports/infrastructure-health-2026-12-17.md).
