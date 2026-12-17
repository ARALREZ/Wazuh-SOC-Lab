# Network Exposure and Hardening — Project 00

**Purpose:** document expected listeners and restrict the Wazuh Server API to the local host when the Dashboard is its only API client.

## Observed lab baseline (2026-11-21)

| Service | Port | Intended exposure |
|---|---:|---|
| Wazuh Dashboard | TCP/443 | Lab network interface |
| Wazuh Agent event receiver | TCP/1514 | Lab network interface |
| Wazuh enrollment | TCP/1515 | Lab network interface; restrict operational use to the lab network |
| Wazuh Server API | TCP/55000 | `127.0.0.1` only |
| Wazuh Indexer REST | TCP/9200 | Loopback only |
| Wazuh Indexer transport | TCP/9300 | Loopback only |

The 2026-11-21 diagnostic showed the API reachable from Fedora at `192.168.122.178:55000`, with IPv4 INPUT policy `ACCEPT`, no INPUT rules and UFW inactive. This proves reachability from the Fedora/libvirt host path; it does not establish Internet exposure.

The Dashboard API configuration points to `https://127.0.0.1:55000`. Direct API access from Fedora should therefore use an SSH tunnel, not a non-loopback listener.

## Restrict the API to loopback

The intended active setting is:

```yaml
host: ['127.0.0.1']
```

The Manager's active configuration was already set to this value at the start of the 2026-12-17 verification. The 2026-12-17 session verified the effective listener and remote inaccessibility; it did not perform the original bind edit during this session. The original change date and a corresponding API configuration backup were not established by this verification record.

### Historical change procedure

**Only change after confirming there is no required non-local API client.** This restarts `wazuh-manager`, briefly interrupting Manager processing and Agent connectivity. Use a maintenance window and keep an SSH session to the Manager open.

On `my-server`, back up the API configuration:

```bash
sudo install -d -o root -g root -m 0700 /var/ossec/backups/project00
TS=$(date -u +%Y%m%dT%H%M%SZ)
sudo cp -a /var/ossec/api/configuration/api.yaml \
  "/var/ossec/backups/project00/api.yaml.pre-loopback-${TS}"
echo "BACKUP=/var/ossec/backups/project00/api.yaml.pre-loopback-${TS}"
sudo sha256sum /var/ossec/api/configuration/api.yaml \
  "/var/ossec/backups/project00/api.yaml.pre-loopback-${TS}"
```

Edit only the expected host setting, validate the exact file state, restart the Manager, then verify local and remote behavior. Do not copy a generic full configuration over the existing file.

Do not flush iptables/nftables, change the default INPUT policy, or alter Docker-managed chains as part of this task.

## Verification record — 2026-12-17

**Host:** `my-server` (`192.168.122.178`)
**Remote verification host:** Fedora
**API configuration:** `/var/ossec/api/configuration/api.yaml`

### Observed configuration and listener

- Active setting: `host: ['127.0.0.1']`.
- Current API configuration SHA256: `438441b9b7066db7f3f99559bc224238d3c53e39377de173e535071142fc7752`.
- Listener: `127.0.0.1:55000` only; no wildcard IPv4/IPv6 listener was shown by `ss`.
- Local unauthenticated API request: HTTP `401` (expected without credentials; confirms the local listener responds).
- Manager LAN address request `https://192.168.122.178:55000/`: curl HTTP `000` / connection refused.
- Fedora `nc -zvw3 192.168.122.178 55000`: `Connection refused`.
- Dashboard API configuration: `url: https://127.0.0.1`, `port: 55000`.
- Fedora to Dashboard TCP/443: connected; HTTPS `/` returned HTTP `302`.
- After the active-restore Manager restart, `wazuh-manager` was active and Agent `001` was `Active`.

### Acceptance status

- [x] API listener bound to `127.0.0.1:55000` only.
- [x] No wildcard listener observed on TCP/55000.
- [x] Local API responds (HTTP 401 without credentials).
- [x] Fedora cannot directly connect to Manager TCP/55000.
- [x] Dashboard HTTPS is reachable from Fedora and returns HTTP 302.
- [x] Agent 001 returned to `Active` after the Manager restart.
- [ ] Dashboard's authenticated API/plugin health explicitly confirmed in the UI.
- [ ] API configuration backup path and backup SHA256 archived.
- [ ] Rollback backup path and restore verification archived.

**Interpretation:** current API exposure is restricted to loopback for the tested Fedora/libvirt path. This is not proof of Internet exposure before the change, nor proof that every possible network path is blocked. No firewall changes were performed. The API configuration file SHA256 above is the current file hash, not a backup hash.

## Direct API administration from Fedora

Use an SSH tunnel rather than exposing TCP/55000:

```bash
ssh -N -L 55000:127.0.0.1:55000 aralrez@192.168.122.178
```

Keep the SSH session open. In another Fedora terminal, use `https://127.0.0.1:55000`.

## Rollback

Use the exact backup path printed when the backup was created:

```bash
sudo cp -a /var/ossec/backups/project00/api.yaml.pre-loopback-TIMESTAMP \
  /var/ossec/api/configuration/api.yaml
sudo systemctl restart wazuh-manager
sudo systemctl is-active wazuh-manager
sudo ss -lntp | grep ':55000'
```

Do not execute the placeholder command until a verified backup path exists.
