# Wazuh Decoders — Project 06

No P06 custom decoder is currently accepted or required.

The reviewed Suricata EVE JSON records are handled by Wazuh built-in JSON decoding. Built-in Suricata alert rule 86601 is the parent used by P06 custom rules. Zeek JSON fields, including dotted fields such as id.orig_h and id.resp_h, were available to wazuh-logtest in the reviewed samples.

Do not copy or modify factory decoders. Do not add a custom decoder solely to populate this directory. Add one only after a reproducible input demonstrates that built-in parsing cannot expose a required field, and include positive, negative and regression tests.
