# Playbook: Endpoint incident triage and containment

Use this playbook for Wazuh and Sysmon endpoint alerts (encoded PowerShell, persistence, failed or unusual logons, and related cases). Record the investigation in a copy of the [incident ticket](../templates/incident-ticket.md).

## Triage

1. Identify the host, account, parent and child process, full command line, file path, hashes, Event IDs and Wazuh rule IDs.
2. Pull matching Windows Security, Sysmon and Linux auth events for the same time window and account or source IP.
3. Enrich IPs, domains and hashes with `scripts/ioc_enrich.py`.
4. Decide the verdict:
   - True positive: unauthorised or unexpected execution, persistence, or logon activity.
   - False positive: approved administrative or lab activity with an expected parent process and a clean enrichment result.
   - Inconclusive: evidence is incomplete. Collect more logs before closing or escalating.

## Containment

Support containment from this procedure. Do not start destructive changes until evidence (paths, hashes, command lines, Event IDs) is recorded in the ticket.

1. Isolate the host from the lab network if execution or persistence is confirmed.
2. Stop the suspicious process if it is still running.
3. Disable or lock the affected account if a credential is suspected.
4. Remove unauthorised Run / RunOnce keys or scheduled tasks after they have been documented.
5. Block confirmed IOCs at the host firewall or on the lab gateway, as available.

## Escalation

Escalate to a senior analyst when more than one host is involved, credentials may have been used, persistence cannot be removed with current access, enrichment is malicious or inconclusive for an unknown binary, or containment cannot be completed.

## Close

Update the ticket with findings, logs reviewed, analysis, containment steps taken, and the escalation or close rationale.
