# Project 02 — Evidence Register

**Scenario:** Web Attack Detection and Active Response
**Environment:** Wazuh 4.14.10-1
**Register updated:** 2026-12-18

## 1. Evidence policy

This directory stores screenshots and sanitized text evidence specific to Project 02. Project 00 contains platform installation, enrollment and baseline deployment evidence; do not duplicate those screenshots here.

A test result and a screenshot are different things. A file's repository presence does not automatically prove that its contents are current or that it covers every stage of a live cycle. Preserve original timestamps and distinguish historical runs from the 2026-12-08/09 closeout tests.

Do not commit passwords, private keys, `client.keys`, API tokens, private certificates or unredacted secrets. Text logs should be reviewed for secrets and irrelevant personal data before publication.

## 2. Existing detection screenshots

The following PNG paths were present in the repository's `main` tree during the 2026-12-09 GitHub inventory check. Presence was verified; this closeout did not re-inspect every image pixel or prove that each screenshot corresponds to the latest run.

| File | Content | Repository presence |
|---|---|---|
| `100020-scanner-detection.png` | Custom scanner alert `100020` | Present |
| `100021-sqli-detection.png` | SQL Injection alert `100021` | Present |
| `100022-xss-detection.png` | XSS alert `100022` | Present |
| `100023-path-traversal-detection.png` | Path Traversal alert `100023` | Present |
| `100024-command-injection.png` | Command Injection alert `100024` | Present |
| `100025-repeated-scanner-correlation.png` | Repeated scanner correlation `100025` | Present |
| `100026-multi-attack-correlation.png` | Multiple web attacks correlation `100026` | Present |
| `100027-scanner-then-exploit.png` | Scanner followed by attack `100027` | Present |
| `100028-trusted-source.png` | Trusted-source alert `100028` | Present |
| `100029-suspicious-uri.png` | Suspicious URI alert `100029` | Present |

## 3. Existing Active Response screenshots

| File | Content | Repository presence |
|---|---|---|
| `active_responses_log.png` | Agent Active Response log with ADD/DELETE | Present |
| `ar_blocked_ip.png` | Manager blocked-host alert `651` | Present |
| `iptables_drop.png` | Actual firewall DROP state | Present |
| `iptables_drop_kali.png` | Kali HTTP failure during a block | Present |
| `http_restored_after_timeout.png` | Kali HTTP success after automatic timeout | Not present under this filename |

The existing screenshots establish historical repository evidence. The new 2026-12-08 text records below provide dated source-log evidence for the latest correlation/response cycles. Do not infer the timestamp of an older screenshot from its filename.

## 4. Active Response text evidence — 2026-12-08

Directory: `active-response/live-20261208/`

| File | Purpose |
|---|---|
| `agent-active-response-cycles.log` | Agent `firewall-drop` ADD/DELETE records for `100026` and `100027`, plus related Apache request lines |
| `manager-correlation-alerts.jsonl` | Six archived Manager alert records: `100026`, `100027`, two `651` and two `652` |
| `manager-current-file-search.log` | Initial search against the current alert file; retained to document why the archive had to be searched |
| `SHA256SUMS` | Integrity manifest for the three source/diagnostic files above |

The Manager source was the rotated file `/var/ossec/logs/alerts/2026/Dec/ossec-alerts-08.json`. The first search of `/var/ossec/logs/alerts/alerts.json` returned no matching records because the events were in the dated archive.

### Cycle timestamps

| Rule | Agent ADD (CET) | Agent DELETE (CET) | Manager response alerts |
|---|---|---|---|
| `100026` | 2026-12-08 14:15:49 | 2026-12-08 14:25:50 | `651` 13:15:49.209Z; `652` 13:25:51.172Z |
| `100027` | 2026-12-08 14:34:57 | 2026-12-08 14:44:58 | `651` 13:34:57.517Z; `652` 13:44:59.311Z |

Times are reproduced as observed. The Agent ADD-to-DELETE log interval is 601 seconds, while the configured timeout is 600 seconds. The Apache extraction in `agent-active-response-cycles.log` contains repeated copies of the matching access-log lines because the capture command scanned overlapping file patterns; do not treat repeated copies as additional independent HTTP requests. The unique Active Response ADD/DELETE records and the Manager JSONL records are the source of truth for the two response cycles.

## 5. Negative live correlation evidence — 2026-12-09

Directory: `correlation/live-20261209/rule-100026-outside-window/`

| File | Purpose |
|---|---|
| `kali-client.log` | Baseline HTTP 200 and four SQLi-pattern requests spaced 181 seconds apart |
| `manager-alerts.log` | Manager monitor showing four `100021` alerts and no `100026`/`100027` |
| `agent-live-monitor.log` | Apache live access-log entries and initial firewall state |
| `agent-postcheck.log` | Post-test firewall state and absence of `100026` Active Response |
| `result.md` | Test objective, observed results, interpretation and acceptance table |
| `SHA256SUMS` | Integrity manifest for the five files above |

The test is a negative live test outside the configured 180-second window. It is not a precise measurement of the exact 180.000-second cutoff. The 181-second margin was intentional.

## 6. Evidence interpretation and acceptance

For a complete Active Response path, correlate the Manager trigger alert, Agent ADD, actual firewall DROP, failed client connection, Agent DELETE, firewall rule removal and successful client connection after expiry. Use records from the same run where available.

For the 2026-12-08 `100027` cycle, the operator confirmed actual INPUT/FORWARD DROP, HTTP 000 during the block, automatic DELETE, absence of the Kali DROP after expiry and HTTP 200 on the subsequent baseline check. For the 2026-12-08 `100026` cycle, the newly archived evidence confirms the correlation alert, ADD/DELETE and Manager `651/652`; the full blocked-client/restore sequence was previously confirmed in the 2026-11-13 live run, not recaptured as a separate 2026-12-08 client test.

A `wazuh-logtest` screenshot or fixture is synthetic rule-matching evidence only. It must not be labelled as proof of Active Response or firewall enforcement.

## 7. Publication status

The 14 existing PNGs above and the three dated text-evidence bundles below were confirmed present in the GitHub `main` inventory on 2026-12-18. The Active Response bundle, outside-window negative-live bundle and final regression output each include a published `SHA256SUMS` manifest. The earlier statement that the text evidence still awaited local staging/commit/push is obsolete.

The following additional screenshots were not found in the repository inventory during this closeout:
- `trusted-source-negative-tests.png`
- `http_restored_after_timeout.png`

Do not mark these as present unless the actual files are added and reviewed.

### Final regression — 2026-12-09

`regression/live-20261209/` contains the final all-suite regression output and its SHA-256 manifest.

Result: **19/19 PASS, 0 FAIL**, exit code 0. This is rule-matching evidence, not Active Response execution evidence.
