# API Exposure Verification — 2026-12-17

**Host:** `my-server` (`192.168.122.178`)  
**Remote test host:** Fedora  
**Result:** PASS for the tested Fedora/libvirt path; evidence limitations below.

| Verification | Observed result |
|---|---|
| `api.yaml` host | `['127.0.0.1']` |
| Current `api.yaml` SHA256 | `438441b9b7066db7f3f99559bc224238d3c53e39377de173e535071142fc7752` |
| `ss` API listener | `127.0.0.1:55000` only |
| Local unauthenticated API request | HTTP 401 |
| Manager LAN API request | curl HTTP 000 / connection refused |
| Fedora TCP/55000 | Connection refused |
| Dashboard API target | `https://127.0.0.1:55000` |
| Fedora TCP/443 | Connected |
| Fedora Dashboard HTTPS `/` | HTTP 302 |
| Agent 001 after Manager restart | Active |

The host was already configured for loopback binding when this validation began. This run verified the effective state; it did not make the original bind change. The hash above is the active configuration hash, not a backup hash. No API rollback backup is claimed in this evidence set.

Dashboard HTTP 302 proves an HTTPS redirect response, not authenticated Wazuh plugin/API health. That UI-level check remains open.

The 2026-11-21 historical evidence showed Fedora reachability to TCP/55000. Neither historical nor current test establishes Internet exposure. The current result proves that direct TCP access from the tested Fedora/libvirt path is refused.
