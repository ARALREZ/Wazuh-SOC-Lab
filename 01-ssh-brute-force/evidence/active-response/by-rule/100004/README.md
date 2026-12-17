# Project 01 — Active Response 100004: Password spraying

- **Trigger rule:** `100004` (level 10)
- **Scenario:** five distinct usernames from one source IP within 300 seconds
- **Response:** `firewall-drop`, `location=local`, 600-second timeout
- **Source shown in the retained capture:** Kali `192.168.122.112`

## Scenario and trigger

The accepted scenario uses five different usernames with invalid
passwords from the same Kali source. The detection rule uses
`same_srcip`, `different_user`, frequency 5 and a 300-second
timeframe. The configured Active Response block for rule `100004`
is present in [the Project 01 response configuration](../../../../wazuh/configs/active-response.xml).

## Directly retained evidence

[Detection and Active Response alert screenshot](../../../100004-password-spraying.png)

The screenshot's displayed search interval is
2026-12-05 20:55:48.646 to 2026-12-06 20:55:48.646. It visibly
contains:

| Displayed event time | Rule | Visible description |
|---|---:|---|
| 2026-12-06 20:55:33.798 | `100004` | SSH Password Spraying: Multiple accounts targeted from `192.168.122.112` |
| 2026-12-06 20:55:35.742 | `651` | Host Blocked by firewall-drop Active Response |

This is a direct visual association between the password-spraying
trigger and the subsequent Wazuh Active Response event.

## Accepted end-to-end result

[Project 01 test report — Active Response and Firewall](../../../../reports/test-results.md#6-active-response-and-firewall)

The report records PASS for Manager alert, Agent `add`, actual
firewall DROP, blocked new TCP/22 connection, automatic `delete`,
firewall rule removal, and restored TCP/22/SSH access for rule
`100004`.

## Evidence boundary

The retained `100004` screenshot proves the trigger alert and the
subsequent Wazuh `651` Active Response event. It does **not** show
the rule-specific firewall table, the `delete` event, or the
post-expiry SSH recovery. No dedicated per-run raw Active Response
JSON or firewall/recovery capture for `100004` is currently stored
in this directory.

Accordingly, the full operational result is reported as PASS in the
accepted test report, while the independently inspectable per-stage
artifact chain remains incomplete for this trigger. Evidence from
rule `100002` or `100005` is not substituted for the missing
`100004` artifacts.

This file is an evidence index created during the 2026-12-17
repository documentation review. It does not represent a new
operational test or a new capture.
