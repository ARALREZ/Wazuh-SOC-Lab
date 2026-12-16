# Zeek — Recovery and Log-Path Notes (16 December 2026)

This additive note records the evening Zeek recovery state.

## Runtime

- Host: my-agent (192.168.122.208)
- Zeek: 9.0.2, standalone
- Interface: enp1s0
- ZeekControl node: zeek
- PID at check: 4940
- Start action: sudo /opt/zeek/bin/zeekctl start zeek

ZeekControl reported running. Its crash-report mail notification failed because /usr/sbin/sendmail was not installed; the Zeek start still succeeded. No mail service was installed.

## Active log directory

/opt/zeek/logs/current resolved to /opt/zeek/spool/zeek.

Fresh files at the recorded check:
- conn.log — 1,165 bytes, modified 20:36:09.
- dns.log — 1,107 bytes, modified 20:35:59.
- ntp.log — 792 bytes, modified 20:35:56.
- capture_loss.log — 104 bytes, modified 20:36:14.
- notice.log — 200 bytes, modified 20:36:14.

New http.log and ssl.log were not present at that check. Previous files were rotated into /opt/zeek/logs/2026-12-16/. Their absence at one timestamp does not prove the analyzers are disabled; file creation depends on relevant events after startup.

netstats reported recvd=784, dropped=0, link=784.

## Wazuh Agent state

Logcollector PID 1454 showed descriptors to deleted pre-recovery HTTP and SSL files in the crash-handling directory, plus /var/log/suricata/eve.json. The filtered output did not show fresh conn.log or dns.log descriptors.

The exact origin of the active Zeek localfile configuration had not yet been established. Do not add duplicate localfile entries. Inspect local ossec.conf, included configuration and any centralized configuration source; record exact path, location, log_format and origin before changing anything.

## Recovery backups

| Archive | SHA-256 |
|---|---|
| /var/backups/p06-zeek/spool-before-recovery-20261216T193511Z.tar.gz | 3b931caba1c0db2b43e1855bc9c71051beeae31df19c0fd25504b5baca7858c1 |
| /var/backups/p06-zeek/logs-current-before-recovery-20261216T193511Z.tar.gz | 8b75c9ba76ba1372824e6d4d614e7ecefdfad10c734a64feb8043c7eb8330953 |

The archives remain on my-agent and are not included in Git.

## Status

**ZEEK_PROCESS_RECOVERED / FRESH_CONN_AND_DNS_LOGS_PRESENT / WAZUH_INGESTION_PENDING / BOOT_PERSISTENCE_PENDING**

Next: establish localfile provenance, verify current Logcollector descriptors, generate controlled DNS and HTTP events, confirm Agent and Manager receipt, then separately validate persistent startup after a controlled VM reboot.
