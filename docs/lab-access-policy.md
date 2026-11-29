# Lab access policy

Policy used when reviewing lab accounts and access requests. It applies only to this home lab. Account names below are fictional lab accounts.

## Roles and groups

| Group | Purpose | Typical accounts |
| --- | --- | --- |
| lab-soc-analysts | Day-to-day triage and reviews | lab-analyst |
| lab-soc-admins | Host and SIEM administration | lab-admin |
| lab-access-requesters | May request access changes | lab-analyst |
| lab-access-approvers | May approve access changes | lab-admin |
| lab-backup-operators | May run LabBackup | lab-backup |
| lab-change-approvers | May approve backup restore or privileged changes | lab-admin |

## Rules

1. Every account must be unique and named. Shared privileged logons are not allowed.
2. Service accounts (`lab-svc-*`, `lab-backup`, `lab-monitor`) must not have interactive or RDP logon (Windows logon types 2 and 10) and must not have an interactive shell on Linux.
3. An account must not belong to both `lab-access-requesters` and `lab-access-approvers`.
4. An account must not belong to both `lab-backup-operators` and `lab-change-approvers`.
5. Membership of `lab-soc-admins` requires a named owner and a recertification date.
6. Privileged accounts with no logon in 30 days must be reviewed and disabled if no longer needed.
7. Access changes are recorded with [templates/access-request-review.md](../templates/access-request-review.md) before they are made.
8. Exceptions are escalated to a senior analyst and recorded in the access-review form.
