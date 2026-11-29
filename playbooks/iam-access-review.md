# Playbook: IAM access review and escalation

Use this playbook for periodic access reviews and for individual user access requests. Check findings against [docs/lab-access-policy.md](../docs/lab-access-policy.md). Record the review in a copy of [templates/access-review.md](../templates/access-review.md) or [templates/access-request-review.md](../templates/access-request-review.md). Use fictional lab accounts only in this repository.

## Export the roster

1. On Ubuntu, run `python3 scripts/export_access_roster.py --output roster.csv`.
2. On Windows, run `scripts/Export-AccessRoster.ps1 -OutputPath roster.csv`. Add `-ActiveDirectory` when reviewing an AD lab domain. AD credentials, if required, come from `AD_SERVER`, `AD_USERNAME` and `AD_PASSWORD` in the environment. Do not commit the CSV or any secrets.
3. Load the export into the access-review form. Do not invent last-logon times or group membership.

## Review

1. For an access request, complete the request-review checklist: who requested what, business reason, requested groups or roles, and whether the request complies with the lab access policy.
2. Look for access anomalies: privileged accounts with no recent logon, unexpected group additions, interactive or RDP logons on service accounts (rule 100115), or accounts that should have been disabled.
3. Look for unauthorised activity: access that was never requested or approved, use of a shared privileged account, or group membership that does not match the approved role.
4. Look for segregation-of-duties conflicts, including:
   - the same account in both `lab-access-requesters` and `lab-access-approvers`
   - the same account in both `lab-backup-operators` and `lab-change-approvers`
   - a shared service account also used for interactive administration

## Outcome

- Approve, approve with a time limit, or reject a request, with the policy clause cited.
- For a review finding, record the conflict or anomaly, the affected account and groups, and the recommended change (remove a group, disable an account, reset a credential).
- Escalate to a senior analyst when a privileged account is involved, when unauthorised activity is suspected, when a SoD conflict cannot be resolved with current access, or when the roster data looks incomplete or inconsistent.
