# Project 03 — Manual and Automated Response Tools

Project 03 has two separate response components. They share the same restricted quarantine utility, but only the canary-specific adapter is connected to Wazuh Active Response.

## 1. Manual quarantine utility

Source: `quarantine-file.sh`  
Deployed command: `/usr/local/sbin/wazuh-project03-quarantine`

### Paths

- Allowed source root: `/opt/wazuh-fim-lab/watch`
- Quarantine root: `/var/lib/wazuh-project03/quarantine`
- Utility audit log: `/var/log/wazuh-project03-quarantine.log`

### Commands

```bash
sudo /usr/local/sbin/wazuh-project03-quarantine init

sudo /usr/local/sbin/wazuh-project03-quarantine quarantine \
  /opt/wazuh-fim-lab/watch/EXAMPLE.txt [EXPECTED_SHA256]

sudo /usr/local/sbin/wazuh-project03-quarantine restore \
  /var/lib/wazuh-project03/quarantine/ITEM_NAME
```

Use only the exact item path returned by the quarantine command. The utility rejects paths outside the watch root, traversal, symlinks, hardlinks and special files. Restore refuses to overwrite an existing destination. A failed restore must not be followed by manual deletion of the payload.

When supplied, `EXPECTED_SHA256` is checked by the utility before the atomic move. The utility records SHA256 and metadata in a root-owned manifest and appends `quarantine`/`restore` JSONL audit events.

The recorded tests preserve inode and tested ACL/user-xattr examples on the lab ext4 setup. Do not generalize this result to every filesystem or xattr namespace.

## 2. Canary-only Wazuh Active Response adapter

Source: `p03-auto-quarantine-canary.py`  
Wazuh command: `p03-auto-quarantine-canary`  
Deployed location on Agent 001: `/var/ossec/active-response/bin/p03-auto-quarantine-canary.py`

The adapter accepts only Wazuh 4.x protocol version 1, command `add`, rule `100038` at level 12, Agent ID `001`, syscheck event `added`, a direct-child canary path and a matching SHA256. It also checks the canary filename, first-line marker, regular-file type, link count, replay state and protected runtime paths before invoking the existing utility.

The adapter invokes the utility using an argument array, without shell interpolation. It writes structured audit records to:

`/var/log/wazuh-project03-active-response-canary.jsonl`

It maintains protected replay state under:

`/var/lib/wazuh-project03/active-response-state`

and uses a runtime lock under:

`/var/lib/wazuh-project03/active-response.lock`

The live run `execd-20261220-002` is documented in [Active Response results](../../tests/active-response/RESULTS-20261220.md).

## 3. Response policy

- Only rule `100038` triggers the adapter.
- Execution location is `local` on Agent 001.
- `timeout_allowed=no`: the operation is stateless and one-shot.
- There is no automatic Active Response `delete` or timeout restore.
- Restore is a separate, administrator-invoked utility operation and is independently audited.
- Rules `100030–100037` remain alert/investigation/manual-response paths.
- Never point the utility or adapter at production-sensitive paths.

See [Active Response design](../../architecture/active-response-plan.md) and [the test matrix](../../tests/active-response/README.md).
