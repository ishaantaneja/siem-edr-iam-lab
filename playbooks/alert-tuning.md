# Playbook: Alert tuning and use-case validation

Use this playbook when an alert is noisy, clearly expected, or a use case needs to be validated after a rule change. See [docs/use-case-notes.md](../docs/use-case-notes.md) for the lab use cases and the current exclusions.

## Validate the use case

1. Confirm what the rule is meant to catch (technique, data source, and the intended true-positive example).
2. Replay or review a known true-positive case (for example the matching Atomic Red Team test or Kali simulation) and confirm the rule still fires.
3. Review recent hits: true positive, false positive, or benign true positive (expected activity that matches the pattern).
4. If the rule is noisy, identify the repeating cause: a broad match, a service or machine account, a known management script, or a built-in rule that fires on every single event.

## Tune

Prefer a child rule over overwriting a built-in rule. Document the change in the use-case notes before deploying it.

Options used in this lab:

- Narrow the match (for example require `EncodedCommand` rather than any `powershell.exe`).
- Correlate with `frequency` and `timeframe` so a single failure does not open a ticket (rules 100102 and 100103).
- Add a level 0 child to suppress a known-good pattern (rule 100110 for the approved LabBackup task, rule 100113 for DWM / UMFD / machine-account 4625 noise).
- Add an account to `wazuh/lists/tuning-exclusions` and reload the list (rules 100111 and 100114). Use this only for lab service accounts that are expected to fail authentication during health checks.
- As a last resort, overwrite a rule with `overwrite="yes"` and the same rule ID, restating the full match. This replaces the original rule. Re-test the use case afterwards.

Do not suppress a rule for a privileged interactive user just to reduce volume.

## After a change

1. Deploy the rule or list, then restart `wazuh-manager`.
2. Re-run the true-positive test and the known-good activity.
3. Watch the rule for a further period and note the result in the use-case notes.
4. If the change was made during an investigation, record it in the ticket and close the false-positive or noisy hit with the tuning follow-up.
