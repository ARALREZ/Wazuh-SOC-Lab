# P06 — Zeek recovery and log-ingestion checkpoint

**Date:** 16 December 2026  
**Host:** my-agent (192.168.122.208)  
**Component:** Zeek 9.0.2 / Wazuh Agent 001  
**Status:** Zeek process recovered and generating fresh connection/DNS logs; Wazuh Logcollector is still associated with deleted pre-recovery HTTP/TLS log files. Fresh Zeek-to-Wazuh ingestion is **not yet verified**.

> Additive operational checkpoint. It supplements the 16 December closeout and does not invalidate evidence collected before recovery.

## 1. Recovery action and result

Before starting Zeek, the existing spool state and current-log directory were archived:

| Backup | SHA256 |
|---|---|
| /var/backups/p06-zeek/spool-before-recovery-20261216T193511Z.tar.gz | 3b931caba1c0db2b43e1855bc9c71051beeae31df19c0fd25504b5baca7858c1 |
| /var/backups/p06-zeek/logs-current-before-recovery-20261216T193511Z.tar.gz | 8b75c9ba76ba1372824e6d4d614e7ecefdfad10c734a64feb8043c7eb8330953 |

Command: sudo /opt/zeek/bin/zeekctl start zeek

ZeekControl reported starting zeek and returned success. It also created a crash report for the previously crashed node. Sending the report failed because /usr/sbin/sendmail was not installed. This notification error did not prevent the node from starting; no mail server was installed.

The subsequent status was:

~~~text
Name  Type        Host       Status   Pid
zeek  standalone  localhost  running  4940
~~~

The process was running with interface enp1s0 in its command line. The old PID-file value 4927 had no corresponding process during the pre-start check.

## 2. Fresh Zeek output

At the check shortly after start, zeekctl netstats reported:

~~~text
zeek: 1797449807.227922 recvd=784 dropped=0 link=784
~~~

The active-log symlink resolved as expected:

~~~text
/opt/zeek/logs/current -> /opt/zeek/spool/zeek
~~~

Fresh files observed under /opt/zeek/spool/zeek:

| File | Size | Modification time |
|---|---:|---|
| conn.log | 1,165 bytes | 20:36:09 |
| dns.log | 1,107 bytes | 20:35:59 |
| ntp.log | 792 bytes | 20:35:56 |
| capture_loss.log | 104 bytes | 20:36:14 |
| notice.log | 200 bytes | 20:36:14 |

http.log and ssl.log were not present in the active spool at that check. Their previous files were rotated into /opt/zeek/logs/2026-12-16/, including the HTTP and SSL logs ending at 20:35:11. Absence at this one timestamp does not prove analyzers are disabled; file creation depends on events after startup.

## 3. Wazuh Logcollector state — unresolved

Logcollector PID 1454 showed descriptors to deleted pre-recovery files:

~~~text
/opt/zeek/spool/tmp/post-terminate-standalone-2026-12-16-20-35-11-4771-crash/http.log (deleted)
/opt/zeek/spool/tmp/post-terminate-standalone-2026-12-16-20-35-11-4771-crash/ssl.log (deleted)
/var/log/suricata/eve.json
~~~

The descriptor inspection did not show open descriptors for the newly created /opt/zeek/spool/zeek/conn.log or dns.log.

Interpretation:
1. Zeek is running and has created fresh conn.log and dns.log.
2. At inspection time, Logcollector still held descriptors referring to deleted HTTP/SSL files from the prior crash-handling directory.
3. The displayed descriptor list did not establish that Logcollector had opened the new Zeek files.
4. Fresh Zeek-to-Wazuh ingestion remains PENDING until effective localfile configuration and collector descriptors are reconciled, followed by a controlled event test and Manager-side verification.

Do not add a second localfile entry merely because the descriptor list is stale. The previous closeout says the exact source of the Zeek path configuration had not been established and no duplicate entry was added. Inspect effective configuration provenance first.

## 4. Previous-boot journal findings

The supplied previous-boot excerpt for 16 December showed routine PackageKit, APT, Anacron, sysstat, fwupd, cron and NetworkManager activity. The filtered excerpt did not show a Zeek-specific segfault, OOM-kill or killed-process message in the queried interval.

The available excerpt does not establish the exact cause of the earlier Zeek termination. Do not record a confirmed VM shutdown, kernel fault or Zeek binary defect without more evidence.

## 5. Status matrix

| Check | Status | Evidence / limitation |
|---|---|---|
| ZeekControl node | PASS | running, PID 4940 |
| Zeek process | PASS | Process present; command line includes -i enp1s0 |
| Packet counters | PASS at observation | recvd=784, dropped=0, link=784 |
| Active log directory | PASS | logs/current resolves to /opt/zeek/spool/zeek |
| Fresh conn.log | PASS | Non-empty |
| Fresh dns.log | PASS | Non-empty |
| Fresh http.log / ssl.log | NOT OBSERVED | Not present at recorded check |
| Logcollector follows fresh Zeek logs | PENDING | Stale deleted HTTP/SSL descriptors; no fresh conn/DNS descriptor shown |
| Zeek events visible on Manager | PENDING | No post-recovery controlled event and Manager proof in this checkpoint |
| Persistent Zeek startup after VM reboot | PENDING | Recovery used zeekctl start; boot persistence not verified |

## 6. Next actions — no configuration changes yet

1. Inspect all Zeek localfile entries in active Agent configuration, included files and any centralized configuration source. Record path, location, log_format and origin.
2. Re-check Logcollector descriptors and confirm whether it has opened current conn.log and dns.log. Do not restart the Agent until configuration source and intended paths have been recorded.
3. Generate one controlled DNS query and one controlled HTTP request from Kali to the Agent; record timestamps and unique marker.
4. Confirm matching records in active Zeek logs, Agent collection and Manager receipt. A local Zeek log alone is not end-to-end proof.
5. After ingestion is confirmed, design and validate persistent Zeek startup. Back up any unit/configuration file before changing it, then test after a controlled VM reboot.
6. Preserve recovery archives and capture command output, timestamps and hashes in the P06 evidence register.

Recovery is complete only when fresh Zeek DNS and HTTP events are demonstrated in active logs, collected by Agent 001 and visible on the Manager with expected source paths and decoded fields. Startup persistence is a separate criterion.

**ZEEK_PROCESS_RECOVERED / FRESH_LOGS_PARTIALLY_PRESENT / WAZUH_INGESTION_PENDING / BOOT_PERSISTENCE_PENDING**
