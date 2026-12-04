# Baseline Verification Tests

## Purpose

Run the read-only checker on each host to validate the Project 00 infrastructure baseline. The checker does not modify configuration, restart services, alter firewall rules or install packages.

## Install/run

Copy `scripts/verify-baseline.sh` to the local checkout and preserve executable mode:

```bash
chmod 0755 00-wazuh-installation-and-agent-deployment/scripts/verify-baseline.sh
```

Run on `my-server`:

```bash
sudo ./00-wazuh-installation-and-agent-deployment/scripts/verify-baseline.sh manager
```

Run on `my-agent`:

```bash
sudo ./00-wazuh-installation-and-agent-deployment/scripts/verify-baseline.sh agent
```

The script exits `0` when there are no failed checks and `1` when one or more checks fail. Missing privileges or invalid usage exits `2`.

## Expected manager checks

- Wazuh Manager, Indexer and Dashboard package versions match `EXPECTED_WAZUH_VERSION` (default `4.14.10-1`).
- Filebeat matches `EXPECTED_FILEBEAT_VERSION` (default `7.10.2-2`).
- All four services are active and enabled.
- Agent ID `001` reports Active.
- Package holds and disabled Wazuh APT source marker are present.
- Dashboard, Agent event receiver and enrollment listeners match the documented bind.
- API is loopback-only on TCP/55000.
- Indexer TCP/9200 and TCP/9300 are loopback-only.

## Expected agent checks

- Agent package version matches `EXPECTED_WAZUH_VERSION`.
- Agent service is active and enabled.
- Package hold and disabled Wazuh APT source marker are present.
- Configured Manager endpoint is `192.168.122.178:1514/TCP` by default.
- TCP connectivity to the Manager succeeds.
- Lab watch path uses `report_changes`; `/etc` uses Who-data.
- The old plain duplicate default-directory declarations have been removed while explicit monitored paths remain.
- Required Agent daemons are running.

## Overrides

The script supports environment variables for expected values. Example:

```bash
sudo EXPECTED_WAZUH_VERSION=4.14.10-1 \
  EXPECTED_MANAGER=192.168.122.178 \
  ./00-wazuh-installation-and-agent-deployment/scripts/verify-baseline.sh agent
```

## Important limitations

- A PASS confirms the observed baseline only. It does not prove detection rule correctness, alert delivery, Dashboard visibility for every alert, or Active Response execution.
- Listener checks are intentionally specific to this lab's documented architecture. Review them before reusing the script in another topology.
- The API loopback check is expected only after completing and validating the network-hardening change in `docs/08-network-exposure-and-hardening.md`.
- Record command output, host, UTC timestamp and exit code in `reports/test-results.md`. Never paste passwords, API tokens, private keys or `client.keys` into evidence.
## Regression validation — 2026-12-04

The Agent baseline checker was corrected after the original process check
reported a false negative for `wazuh-logcollector`. Linux `comm` names can
be truncated; the previous `pgrep -x "$proc"` could therefore fail to match
the full process name.

The corrected process check uses:

```bash
pgrep -f -x "/var/ossec/bin/${proc}"
```

The checker also verifies that `pgrep` is installed.

Validation performed on 2026-12-04:

- `bash -n scripts/verify-baseline.sh`: PASS.
- Local and remote Agent checker SHA256 matched:
  `9bbab339842044959af33b441770fd51957b72fd90a58b74a1bba446c98d158c`.
- Agent run: 20 PASS, 0 WARN, 0 FAIL; `RESULT: PASS`.
- All five processes were detected: `wazuh-agentd`, `wazuh-logcollector`,
  `wazuh-syscheckd`, `wazuh-modulesd` and `wazuh-execd`.

Evidence: `../../evidence/baseline-2026-12-04/`.

The checker is read-only. This regression did not restart services, modify
Agent configuration or install packages.
