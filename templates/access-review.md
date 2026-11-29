# Access review

Use a new copy of this template for each review cycle. Populate accounts from `scripts/export_access_roster.py` or `scripts/Export-AccessRoster.ps1`, not from memory. Use fictional lab accounts only. Do not invent last-logon times, group membership, or findings.

| Field | Value |
| --- | --- |
| Review ID | |
| Date (Asia/Calcutta) | |
| Reviewer | |
| Scope (hosts / source) | Linux local / Windows local / AD / mixed |
| Roster file (kept offline) | |
| Policy reference | [docs/lab-access-policy.md](../docs/lab-access-policy.md) |
| Status | In progress / Escalated / Complete |

## Scope summary

<!-- Hosts, account types and the period covered. Note any accounts the exporter could not enrich (for example lastlog unavailable). -->

## Access anomalies

<!-- Privileged accounts with no recent logon, unexpected groups, interactive or RDP use of a service account, accounts that should be disabled. Leave blank if none were found; do not invent rows. -->

| Account | Host | Finding | Policy clause | Recommended action |
| --- | --- | --- | --- | --- |
| | | | | |

## Unauthorised activity

<!-- Access that was never requested or approved, use of a shared privileged account, or membership that does not match the approved role. -->

| Account | Host | Finding | Policy clause | Recommended action |
| --- | --- | --- | --- | --- |
| | | | | |

## Segregation-of-duties conflicts

<!-- For example the same account in lab-access-requesters and lab-access-approvers, or in lab-backup-operators and lab-change-approvers. -->

| Account | Conflicting groups or roles | Policy clause | Recommended action |
| --- | --- | --- | --- |
| | | | |

## Other notes

<!-- Follow-up with account owners, open tickets, or data quality issues in the roster. -->

## Escalation to a senior analyst

<!-- Who was notified, when, and why, or "not escalated" with the reason. -->

## Outcome

<!-- Completed actions, residual exceptions, and the next review date. -->
