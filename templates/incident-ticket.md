# Incident ticket

Use a new copy of this template for each investigation. Fill in facts from the SIEM and EDR evidence. Do not invent values.

| Field | Value |
| --- | --- |
| Ticket ID | |
| Date opened (Asia/Calcutta) | |
| Analyst | |
| Alert or rule name | |
| Severity | Low / Medium / High / Critical |
| Status | Open / Contained / Escalated / Closed |
| Verdict | True positive / False positive / Benign true positive / Inconclusive |
| Related playbook | Endpoint containment / Alert tuning / IAM access review / Other |
| ATT&CK technique(s) | |

## Summary

<!-- One short paragraph: what fired, on which host or account, and the current verdict. -->

## Affected assets

| Host / account / IP | Role | Notes |
| --- | --- | --- |
| | | |

## Findings

<!-- What was confirmed: process, persistence, logon path, IOC hits, or why the alert is a false positive. -->

## Logs

<!-- Sources reviewed and the relevant events. Do not paste secrets. -->

- Wazuh rule IDs:
- Windows Security Event IDs:
- Sysmon Event IDs:
- Linux auth.log:
- Other:

| Time (Asia/Calcutta) | Event | Source (Wazuh rule, Event ID, host) |
| --- | --- | --- |
| | | |

## Analysis

<!-- How the logs, enrichment (`scripts/ioc_enrich.py`) and context support the verdict. -->

- IOCs (IPs, domains, hashes, URLs) and enrichment:
- Files / artefacts preserved (path, hash, where stored):

## Containment steps taken

<!-- Actions taken or requested, and when. Isolation, process stop, account lock, persistence removal, IOC block. -->

## Escalation to a senior analyst

<!-- Who was notified, when, and why, or "not escalated" with the reason. -->

## Close notes

<!-- Final verdict, residual risk, and any rule-tuning or access-review follow-up. -->
