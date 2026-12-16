# Project 06 — Wazuh Integration

## Data sources

Agent `001` (`my-agent`, `192.168.122.208`) supplies network telemetry to Manager `my-server` (`192.168.122.178`). The two observed log sources are:

- Zeek connection JSON: `/opt/zeek/spool/zeek/conn.log` (Wazuh archive location was also reported as `/opt/zeek/logs/current/conn.log`).
- Suricata EVE JSON: `/var/log/suricata/eve.json`.

During the 16 December operator check, the Wazuh Logcollector process had open file descriptors for both files. The exact distribution source of the Zeek path was not established. Do not add a duplicate local collection entry.

## Decoding

Wazuh native JSON decoding exposes Zeek dynamic fields such as `id.orig_h`, `id.resp_h`, `id.resp_p`, `proto`, and `community_id`, and Suricata fields such as `event_type`, `src_ip`, `src_port`, `dest_ip`, `dest_port`, `proto`, and `community_id`.

The experimental `source-ip-alias.xml` decoder is not active and must not be reintroduced.

## Local rule file

Live Manager file: `/var/ossec/etc/rules/network_rules.xml`.

Rules `100062–100068` implement the validated P06 detections. Rules `100070` and `100071` are level-1 `no_log` helper rules. Rule `100069` is the synthetic-tested cross-sensor correlation:

```xml
<rule id="100069" level="5" frequency="2" timeframe="120">
  <if_sid>100071</if_sid>
  <if_matched_sid>100070</if_matched_sid>
  <same_field>community_id</same_field>
  <description>Cross-sensor correlation: Zeek and Suricata observed the same SSH flow. Community ID: $(community_id).</description>
  <group>p06,cross_sensor,zeek,suricata,ssh_correlation,</group>
</rule>
```

The XML definition order is `100070`, `100071`, `100069`. The final operator audit on 16.12.2026 confirmed the order, levels, `no_log` helper options, and field conditions. `wazuh-analysisd -t` passed.

## 100069 validation boundary

Synthetic `wazuh-logtest` scenarios passed:

1. Zeek followed by Suricata with identical Community ID → `100069`, level 5.
2. Different Community IDs → no `100069`.
3. Suricata event only → no `100069`.

A live Wazuh `100069` alert is **not confirmed**. Sensor-level correlation was confirmed directly in Zeek and Suricata for the same controlled 5-tuple and Community ID, but the available live Manager alert/archive queries were not synchronized with the corresponding Kali traffic tests. The Manager-side delivery sequence remains unverified.

## Operational settings

- Manager version: Wazuh 4.14.10.
- `logall=no` and `logall_json=no` in final configuration.
- P06 Active Response disabled; no response attached to `100062–100071`.
- `100068` retains a disabled `firewall-drop` configuration entry (`disabled=yes`, `location=local`, `timeout=45`).

See `../STATUS.md`, `../reports/test-results.md`, and `../evidence/README.md`.
