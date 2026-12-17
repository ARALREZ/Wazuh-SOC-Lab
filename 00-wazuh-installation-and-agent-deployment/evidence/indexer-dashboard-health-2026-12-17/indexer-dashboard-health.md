# Indexer and Dashboard Health Verification — 2026-12-17

**Host:** `my-server`  
**Indexer:** Wazuh Indexer `4.14.10-1`  
**Dashboard:** Wazuh Dashboard `4.14.10-1`  
**Result:** PASS for final cluster state and endpoint reachability; startup and resource observations retained below.

## Authenticated Indexer results

The existing administrator credential was read from the protected installation archive in memory. No password was printed, changed, or extracted to a new file.

| Endpoint | HTTP | Result |
|---|---:|---|
| `/_plugins/_security/authinfo` | 200 | Authenticated as `admin`; roles included `own_index` and `all_access` |
| `/_cluster/health` | 200 | `green` |
| `/_cat/nodes` | 200 | One node, `node-1` |
| `/_cat/indices/.opendistro_security,.kibana` | 200 | Both indices green |
| `/_cat/allocation` | 200 | 120 shards, 44% disk used |
| `/_cluster/health/.opendistro_security` | 200 | `green`, one active primary, zero unassigned |
| `/_cluster/health/.kibana` | 200 | `green`, one active primary, zero unassigned |
| `/_cat/shards/...&expand_wildcards=all` | 400 | Unsupported parameter on this endpoint; not a shard health failure |

Cluster health values:

- `number_of_nodes`: 1
- `number_of_data_nodes`: 1
- `active_primary_shards`: 120
- `active_shards`: 120
- `unassigned_shards`: 0
- `initializing_shards`: 0
- `pending_tasks`: 0
- `active_shards_percent_as_number`: 100.0

The `.opendistro_security` index was green with 1 primary shard and 0 replicas. `.kibana_1` was green with 1 primary shard and 0 replicas. Their individual cluster-health endpoints also returned green.

## Dashboard results

- `wazuh-dashboard` service: `active`.
- Local HTTPS `/`: HTTP `302`.
- Fedora TCP/443: connected.
- Fedora HTTPS `/`: HTTP `302`.
- Dashboard is configured to connect to `https://127.0.0.1:9200` for Indexer and `https://127.0.0.1:55000` for Wazuh API.

HTTP 302 confirms the Dashboard web endpoint responds and redirects. A separate authenticated visual check of the application and its Wazuh API integration remains required before claiming complete UI health.

## Startup observations and warnings

During the 08:02–08:04 UTC startup interval, Dashboard logged connection refusals to `127.0.0.1:9200`; Indexer logged temporary `No shard available` / `Not yet initialized` messages for `.opendistro_security`, and Dashboard recorded `all shards failed`. The later authenticated check at approximately 08:10 UTC returned a green cluster with all 120 primary shards active and no unassigned shards. No Security index repair, `securityadmin.sh`, password reset, index deletion, or service restart was performed as a remediation.

Other observed Indexer messages:

- Auditlog default endpoint could not be created; the log stated auditlog might not work properly. This is a separate follow-up item, not proof of red cluster health.
- The SQL plugin warned that a master key is required for create/update datasource APIs.
- A compliance salt warning was emitted.

## Resource snapshot

At the sampled `_cat/nodes` check: heap 73%, reported RAM 98%, CPU 48%, load averages 1.87 / 2.63 / 2.76. A nearby host-level `free -h` sample showed 7.8 GiB total RAM, 2.7 GiB available and 1.8 GiB of 4 GiB swap used. Record these as a resource observation for follow-up; they did not prevent the cluster from reporting green. Recheck under representative workload before treating this as a sustained capacity issue.

## Archive and credential handling

The installation archive `/home/aralrez/wazuh-install-files.tar` was root-owned with mode `0600`; SHA256 observed: `500ad8814f69ff49755a9a08ddd767e4cdc4059b1f1fee9834a4e90e177e369f`. It contains `wazuh-install-files/wazuh-passwords.txt` and private key material. Do not commit the archive, password file, or private keys to Git. The admin password was not printed in the audit output.

## Evidence limitation

The endpoint results were supplied as operator terminal output. A separate sanitized raw API response file was not saved to the repository in this run. The report intentionally records only non-secret results.
