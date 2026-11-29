# Access request review

Use a new copy of this template for each user access request. Check the request against [docs/lab-access-policy.md](../docs/lab-access-policy.md). Use fictional lab accounts only. Do not invent approvals.

| Field | Value |
| --- | --- |
| Request ID | |
| Date received (Asia/Calcutta) | |
| Reviewer | |
| Requester account | |
| Manager or sponsor | |
| Requested host or directory | |
| Requested groups or roles | |
| Access type | New / Change / Recertify / Revoke |
| Duration | Permanent / Until (date) |
| Status | Pending / Approved / Approved with limit / Rejected / Escalated |

## Business reason

<!-- Why the access is needed, in the requester's words. -->

## Policy checks

- [ ] Requester is an identified lab account (not a shared or service account used for interactive work).
- [ ] Requested groups match the role in the lab access policy.
- [ ] The change does not place the account in both `lab-access-requesters` and `lab-access-approvers`.
- [ ] The change does not place the account in both `lab-backup-operators` and `lab-change-approvers`.
- [ ] Service accounts (`lab-svc-*`, `lab-backup`, `lab-monitor`) are not granted interactive or RDP logon.
- [ ] Privileged groups (`lab-soc-admins`) have a named owner and a review date.
- [ ] Existing group membership was checked in the latest roster export.

Notes (cite the policy clause for any failed check):

## Decision

| Field | Value |
| --- | --- |
| Decision | Approve / Approve with limit / Reject / Escalate |
| Groups or roles granted | |
| Time limit (if any) | |
| Decision date (Asia/Calcutta) | |

Rationale:

## Escalation to a senior analyst

<!-- Required for privileged group requests, SoD exceptions, or incomplete evidence. Who was notified, when, and why, or "not escalated". -->
