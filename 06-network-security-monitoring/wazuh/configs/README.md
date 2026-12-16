# Wazuh Configuration — Project 06

This directory is reserved for reviewed, portable Wazuh configuration fragments.

Known live log sources:
- Zeek: /opt/zeek/spool/zeek; /opt/zeek/logs/current resolves here.
- Suricata: /var/log/suricata/eve.json.

The closeout did not establish the exact provenance of the Zeek localfile configuration. A post-recovery Logcollector inspection showed stale descriptors to deleted HTTP/SSL files and did not show fresh conn/DNS descriptors. This repository intentionally does not publish an unverified localfile snippet.

Before adding a fragment:
1. Inspect the complete active Agent configuration and included files.
2. Check any centrally managed configuration source.
3. Identify existing localfile entries and record path, location, log_format and origin.
4. Confirm there is no duplicate collection entry.
5. Back up the exact live file before edits.
6. Merge only the reviewed block; never replace the whole ossec.conf.

Global Manager archive settings were restored to logall=no and logall_json=no after temporary diagnostics. Do not enable them globally without backup, retention and storage controls.
