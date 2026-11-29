# Use-case notes and alert tuning

Detection use cases deployed in `wazuh/local_rules.xml`, and the tuning applied so expected lab activity does not open a ticket. These are rule-design notes, not completed incident records.

## Encoded PowerShell (T1059.001)

- Data source: Sysmon Event ID 1, Wazuh parent rule 61603.
- Ticketed rule: 100100, level 12, when the image is `powershell.exe` or `pwsh.exe` and the command line uses `-EncodedCommand` (including shortened `-e` / `-enc` forms).
- Why this shape: alerting on every PowerShell process is noisy, because routine administration uses PowerShell. The use case is limited to encoded command lines, which match T1059.001 Atomic Test #15.
- Validation: run Atomic Test #15 and confirm rule 100100 fires. A plain `powershell.exe -File` admin command should not fire 100100.

## Registry Run / RunOnce persistence (T1547.001)

- Data source: Sysmon Event ID 13, parent rule 61615.
- Ticketed rule: 100101, level 10.
- Validation: T1547.001 Atomic Test #1 (Reg Key Run).

## Scheduled task persistence (T1053.005)

- Data source: Sysmon Event ID 1 for `schtasks.exe` with `/create` or `/change`.
- Ticketed rule: 100104, level 10.
- Tuning: rule 100110 (level 0) suppresses creation or change of the approved `LabBackup` task (`/tn LabBackup`). Other task names still fire 100104.
- Validation: T1053.005 Atomic Test #2 should still fire 100104. A `schtasks /create /tn LabBackup` command should be suppressed by 100110.

## Failed SSH or Windows logons (T1110.001)

- Data sources: sshd authentication failures (parent 5716) and Windows Event ID 4625 (parent 60122).
- Ticketed rules: 100102 and 100103, level 10, when eight failures from the same source occur in 120 seconds. A single failure is not a ticket.
- Tuning: rule 100113 (level 0) drops Windows 4625 events for DWM, UMFD and machine accounts, which are a common source of noise. Rules 100111 and 100114 (level 0) drop failures for accounts in `wazuh/lists/tuning-exclusions` (currently `lab-monitor` and `lab-backup`), which are lab health-check or backup accounts.
- Validation: a Kali Hydra burst against SSH or RDP should still fire 100102 or 100103 for ordinary user accounts.

## Unusual service-account logon (T1078)

- Data source: Windows Event ID 4624, parent rule 60106.
- Ticketed rule: 100115, level 10, when `lab-svc-*`, `lab-backup` or `lab-monitor` has an interactive (type 2) or RDP (type 10) logon, which the [lab access policy](lab-access-policy.md) does not allow.
- Validation: an interactive logon as `lab-backup` should fire 100115. A scheduled, non-interactive service logon should not.

## How to add an exclusion

1. Confirm the hit is expected and is not hiding a privileged interactive user.
2. Prefer a specific child rule (as with 100110 or 100113) over a broad list entry.
3. For a lab service account that must be ignored on failed logons, add a `account:` line to `wazuh/lists/tuning-exclusions`, deploy it, and reload the manager.
4. Re-test the true-positive case and record the change here. Use [playbooks/alert-tuning.md](../playbooks/alert-tuning.md).
