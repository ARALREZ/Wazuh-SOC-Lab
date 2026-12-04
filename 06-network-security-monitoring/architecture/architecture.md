# Project 06 — Architecture

## Purpose

Detect suspicious network behaviour by analysing protocol metadata and network security alerts. The project focuses on scanning, unusual connections, DNS anomalies, suspicious HTTP/TLS patterns and indicators associated with command-and-control or lateral movement.

## Telemetry sources

Zeek, Suricata, DNS, HTTP, TLS, connection metadata and Wazuh Agent/Manager telemetry.

The initial implementation must define the event source, transport, parser/decoder, required fields, timestamp semantics, source identity and failure behaviour. Retain representative sanitised raw events before writing custom rules.

## Logical components

```text
Domain / lab activity
        |
        v
Native telemetry source / sensor
        |  structured events
        v
Collector or Wazuh Agent
        |  authenticated event forwarding
        v
Wazuh Manager
        |
        +--> built-in decoders and rules
        +--> project decoder/rules (100070–100079)
        +--> alerts and Dashboard
        |
        v
Analyst triage and evidence collection
        |
        +--> optional, separately validated response
```

## Detection scope

- Port/service reconnaissance patterns and repeated connection attempts.
- DNS anomalies, unusual query volume and suspicious domain indicators.
- Suspicious HTTP methods, URI patterns and unusual user-agent behaviour.
- TLS certificate, SNI and connection metadata anomalies.
- Suricata signature alerts correlated with Zeek connection and protocol metadata.
- Repeated or multi-stage activity grouped by a validated source/destination pair.

## Scope boundaries

Project 06 analyses network-side telemetry. It does not replace Project 01 SSH authentication detection, Project 02 application request-pattern detection, or Project 05 file-based malware analysis. Do not equate an IDS signature with proof of compromise.

## Data quality and security

- Validate timestamps, source identity and required event fields.
- Treat every alert field as untrusted input for response actions.
- Normalise identifiers consistently and document any lossy transformation.
- Bound event size, correlation windows and retained test data.
- Keep secrets, tokens, private keys and unredacted personal data out of Git.
- Preserve the Project 00 platform baseline and unrelated project configuration.

## Dependencies

Pin tool versions and document operating-system support before deployment. Separate required components from optional enrichment sources. A sensor or integration being installed is not proof that events reach the Manager.
