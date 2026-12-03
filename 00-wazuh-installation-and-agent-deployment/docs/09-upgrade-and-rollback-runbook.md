# Wazuh Upgrade and Rollback Runbook — Project 00

## Current pinned baseline

| Component | Host | Current version |
|---|---|---:|
| Wazuh Manager | `my-server` | `4.14.10-1` |
| Wazuh Indexer | `my-server` | `4.14.10-1` |
| Wazuh Dashboard | `my-server` | `4.14.10-1` |
| Wazuh Agent | `my-agent` | `4.14.10-1` |
| Filebeat | `my-server` | `7.10.2-2` |

The Wazuh packages are held and the Wazuh APT source is disabled. This is version pinning for lab stability, not an upgrade strategy.

## Preconditions

1. Read the target release notes and official upgrade guide for the exact installed-to-target path.
2. Confirm the compatibility matrix and required upgrade order for Manager, Indexer, Dashboard, Filebeat and Agent.
3. Take powered-off VM snapshots of `my-server` and `my-agent`; record snapshot names and timestamps.
4. Confirm enough free disk space on both VMs.
5. Back up Wazuh configuration, custom rules, decoders, integrations, certificates and required data using the official backup procedure.
6. Record current package versions, package holds, service states, agent IDs, indexer health and Dashboard/API health.
7. Ensure a maintenance window and console access are available. Do not depend solely on the service being upgraded for remote access.
8. Preserve unrelated Tracecat/Temporal Docker services, containers and volumes on `my-server`.

## Upgrade execution policy

- Upgrade only to a release explicitly selected after release-note and compatibility review.
- Do not run a blind `apt upgrade`, `apt full-upgrade` or broad package update.
- Do not unhold all Wazuh packages as a blanket operation.
- Follow the exact official Wazuh upgrade order and commands for the selected release.
- Keep the Wazuh central components on mutually compatible versions. Confirm Manager/Agent compatibility from the release-specific documentation.
- Verify each stage before proceeding to the next component.
- Upgrade the Agent only after the Manager upgrade is healthy and the official guide permits the target Agent version.
- Reapply package holds and source policy only after the upgrade is complete and verified.

## Post-upgrade acceptance

- [ ] All installed package versions match the selected target plan.
- [ ] Manager, Indexer, Dashboard and Filebeat services are active and enabled.
- [ ] Agent 001 is Active and reconnects to TCP/1514.
- [ ] Dashboard opens and reports a healthy API connection.
- [ ] Indexer health is verified with authenticated/local checks.
- [ ] Custom rules and decoders pass `wazuh-analysisd -t`.
- [ ] Active Response configuration passes `wazuh-execd -t`.
- [ ] A controlled SSH event reaches the Manager.
- [ ] FIM create/modify/delete validation passes on the dedicated lab watch path.
- [ ] Projects 01–04 are regression-tested against the upgraded release before being marked compatible.
- [ ] Package holds and repository source state are intentionally restored.
- [ ] Evidence, versions and dates are updated in this project.

## Rollback decision

If a component fails health checks, Agent connectivity does not recover, custom detections regress, or the Indexer/Dashboard cannot be restored within the maintenance window, stop the upgrade. Use the official version-specific rollback procedure where supported. VM snapshot restoration is the lab recovery path when a package-level rollback is unsupported or unreliable.

Restore the Manager and Agent snapshots as a coordinated pair unless the official compatibility guidance explicitly supports the resulting mixed versions. Do not restore only one VM and leave an incompatible pair running.

## Prohibited recovery shortcuts

- No `git reset --hard`, `git clean`, or global stash as part of VM rollback.
- No `docker system prune`, volume deletion or broad Docker cleanup on `my-server`.
- No deletion of `/var/ossec` as a cleanup shortcut.
- No assumption that restoring package versions alone restores Indexer data or certificates.
- No claim of successful rollback until services, Agent 001, Dashboard, Indexer and project regressions have been rechecked.

## Change record template

Record the following in the project test report for every upgrade attempt:

- Change ID and UTC start/end timestamps.
- Source and target versions for each component.
- Official upgrade guide and release-note URLs.
- Snapshot names and backup paths.
- Commands executed and exit codes.
- Service, API, Indexer, Agent and regression outcomes.
- Rollback decision, actions and final state.
