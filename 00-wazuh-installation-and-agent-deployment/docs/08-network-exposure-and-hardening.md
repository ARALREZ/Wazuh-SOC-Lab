# Network Exposure and Hardening — Project 00

**Purpose:** document the expected listeners and restrict the Wazuh Server API to the local host when the Dashboard is its only API client.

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

The Dashboard API configuration points to `https://127.0.0.1:55000`. No non-documentation references to port 55000 were found in tracked repository files at the time of review. Direct API access from Fedora will therefore be replaced by an SSH tunnel, unless an additional client is explicitly identified.

## Restrict the API to loopback

**Change only after confirming there is no required non-local API client.** This restarts `wazuh-manager`, briefly interrupting Manager processing and Agent connectivity. Use a maintenance window and keep an SSH session to the Manager open.

### 1. Back up the API configuration

On `my-server`:

```bash
sudo install -d -o root -g root -m 0700 /var/ossec/backups/project00
TS=$(date -u +%Y%m%dT%H%M%SZ)
sudo cp -a /var/ossec/api/configuration/api.yaml \
  "/var/ossec/backups/project00/api.yaml.pre-loopback-${TS}"
echo "BACKUP=/var/ossec/backups/project00/api.yaml.pre-loopback-${TS}"
sudo sha256sum /var/ossec/api/configuration/api.yaml \
  "/var/ossec/backups/project00/api.yaml.pre-loopback-${TS}"
```

### 2. Change the host setting precisely

The current file has a single commented default line `# host: ['0.0.0.0', '::']`. The following edit refuses to continue if that exact expected state has changed:

```bash
sudo python3 - <<'PY'
from pathlib import Path
p = Path('/var/ossec/api/configuration/api.yaml')
s = p.read_text(encoding='utf-8')
old = "# host: ['0.0.0.0', '::']"
new = "host: ['127.0.0.1']"
if s.count(old) != 1:
    raise SystemExit(f'REFUSED: expected exactly one default host line, found {s.count(old)}')
p.write_text(s.replace(old, new, 1), encoding='utf-8')
print('Updated API bind to 127.0.0.1')
PY

sudo grep -nE '^[[:space:]]*host:|^[[:space:]]*port:' \
  /var/ossec/api/configuration/api.yaml
```

### 3. Apply and verify

```bash
sudo systemctl restart wazuh-manager
sudo systemctl is-active wazuh-manager
sudo /var/ossec/bin/wazuh-control status | grep -E 'wazuh-apid|wazuh-remoted|wazuh-analysisd'
sudo ss -lntp | grep ':55000'

# Expected: API answers locally; HTTP 401 is normal without credentials.
curl -k -sS --connect-timeout 3 -o /dev/null \
  -w 'loopback HTTP %{http_code}\n' https://127.0.0.1:55000/

# Expected: no listener on the Manager's LAN address.
curl -k -sS --connect-timeout 3 -o /dev/null \
  -w 'LAN HTTP %{http_code}\n' https://192.168.122.178:55000/ || true
```

Then from Fedora:

```bash
nc -zvw3 192.168.122.178 55000
```

Expected: connection fails. Dashboard should remain accessible on `https://192.168.122.178` and its API connection remains local.

### 4. Direct API administration from Fedora (when needed)

Use an SSH tunnel rather than exposing TCP/55000:

```bash
ssh -N -L 55000:127.0.0.1:55000 aralrez@192.168.122.178
```

Keep that SSH session open. In another Fedora terminal, use `https://127.0.0.1:55000`.

## Rollback

Use the exact backup path printed during step 1:

```bash
sudo cp -a /var/ossec/backups/project00/api.yaml.pre-loopback-TIMESTAMP \
  /var/ossec/api/configuration/api.yaml
sudo systemctl restart wazuh-manager
sudo systemctl is-active wazuh-manager
sudo ss -lntp | grep ':55000'
```

Do not flush iptables/nftables, change the default INPUT policy, or alter Docker-managed chains as part of this task.

## Acceptance criteria

- [ ] API listener is bound to `127.0.0.1:55000` only.
- [ ] No wildcard IPv4/IPv6 listener exists on TCP/55000.
- [ ] Local API responds (unauthenticated HTTP 401 is acceptable).
- [ ] Fedora cannot directly connect to Manager TCP/55000.
- [ ] Dashboard remains reachable and reports API connectivity.
- [ ] Agent 001 returns to `Active` after the Manager restart.
- [ ] API configuration backup and SHA256 are recorded.
- [ ] Rollback command and backup location are recorded.
