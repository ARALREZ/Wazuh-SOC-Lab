# P06 Zeek–Wazuh integration — operational addendum

**Date:** 16.12.2026  
**Purpose:** supersede earlier planning text in the Zeek configuration guide that described Wazuh integration as not yet configured.

## Confirmed runtime state

- Zeek 9.0.2 ran on `my-agent` using `enp1s0`.
- Zeek wrote connection records to `/opt/zeek/spool/zeek/conn.log`.
- During the operator check, Wazuh Logcollector had an open file descriptor for this file.
- Wazuh Manager archives showed a JSON-decoded Zeek event with location `/opt/zeek/logs/current/conn.log` during the temporary archive diagnostic.
- The local Agent `ossec.conf` did not show a matching `localfile` entry in the inspected excerpt. Searching the `default` shared-group directory also did not find the path. The exact source of the active collection setting was not established; do not infer it.
- Do not add a duplicate `localfile` entry while Logcollector already monitors the active Zeek file.

## Wazuh rule mapping

- `100065`: Zeek DNS NXDOMAIN helper, `no_log`.
- `100066`: DNS NXDOMAIN burst, 8 events / 120 seconds.
- `100067`: Zeek HTTP 404 helper, `no_log`.
- `100068`: HTTP 404 URI enumeration, 8 distinct URI values / 120 seconds.
- `100070`: Zeek SSH connection helper, level 1, `no_log`.

Native JSON decoding is in use. The experimental `source-ip-alias.xml` decoder remains outside the active decoder directory and must not be restored.

## Evidence boundary

The Logcollector file descriptor and successful Zeek-derived detections establish active collection. They do not identify the precise configuration distribution source. Preserve that distinction in future documentation.
