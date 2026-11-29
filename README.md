# SOC Home Lab: SIEM, EDR And Access Reviews

SOC lab administering Wazuh (SIEM) and Sysmon (EDR) on Windows and Linux hosts to monitor threats, triage alerts, tune use cases, document incident tickets, support containment from response playbooks, and practise IAM access reviews for anomalies and segregation-of-duties conflicts.

## Architecture

```mermaid
flowchart LR
    Kali[Kali + Atomic Red Team] -->|attacks| Win[Windows 11 + Sysmon]
    Kali -->|attacks| Ubu[Ubuntu]
    Win -->|Windows Event, Sysmon| Mgr[Wazuh manager]
    Ubu -->|Linux auth logs| Mgr
    Mgr --> Idx[Wazuh indexer]
    Idx --> Dash[Wazuh dashboard]
    Win -->|account roster| Review[IAM access review]
    Ubu -->|account roster| Review
```

## Stack

- Wazuh SIEM 4.14.11 (Docker single-node)
- Sysmon on Windows 11
- Ubuntu endpoint (auth logs)
- Kali Linux and Atomic Red Team
- Python IOC enrichment (VirusTotal, AbuseIPDB)
- Linux and Windows or AD access-roster export for IAM reviews

## Hosts

| Host | Role |
| --- | --- |
| Wazuh manager (Docker) | SIEM, custom rules and alert tuning |
| Windows 11 | Endpoint with Sysmon and a Wazuh agent |
| Ubuntu | Endpoint forwarding auth logs with a Wazuh agent |
| Kali | Attack host for Atomic Red Team and brute-force simulations |

## Attack and review scenarios

Eight ATT&CK-mapped scenarios covering endpoint activity, a noisy alert that needs tuning, and an IAM access review. Atomic test numbers are from [redcanaryco/atomic-red-team](https://github.com/redcanaryco/atomic-red-team). Rows without an Atomic test are driven from Kali, a lab mailbox, or a lab access review.

| Scenario | ATT&CK | Atomic Red Team / source |
| --- | --- | --- |
| Encoded / malicious PowerShell | [T1059.001](https://attack.mitre.org/techniques/T1059/001/) | T1059.001 Atomic Test #15 (EncodedCommand parameter variations) |
| Persistence: Registry Run key | [T1547.001](https://attack.mitre.org/techniques/T1547/001/) | T1547.001 Atomic Test #1 (Reg Key Run) |
| Persistence: Scheduled task | [T1053.005](https://attack.mitre.org/techniques/T1053/005/) | T1053.005 Atomic Test #2 (Scheduled task Local) |
| Failed SSH or Windows logons | [T1110.001](https://attack.mitre.org/techniques/T1110/001/), [T1021.001](https://attack.mitre.org/techniques/T1021/001/) | Kali (Hydra). T1110.001 has no SSH- or RDP-specific Atomic test. |
| Unusual logon on a service account | [T1078](https://attack.mitre.org/techniques/T1078/) | Lab logon review (interactive or RDP logon on a service account) |
| Phishing-related IOC hits | [T1566.002](https://attack.mitre.org/techniques/T1566/002/), [T1204.001](https://attack.mitre.org/techniques/T1204/001/) | Lab mailbox / user report, enriched with `scripts/ioc_enrich.py` |
| Noisy false-positive alert (tuning) | [T1053.005](https://attack.mitre.org/techniques/T1053/005/) | Approved `LabBackup` scheduled task, reviewed as a false positive and suppressed by rule 100110. See [docs/use-case-notes.md](docs/use-case-notes.md). |
| IAM access review / SoD conflict | [T1078](https://attack.mitre.org/techniques/T1078/) | Lab access roster and [templates/access-review.md](templates/access-review.md). No Atomic test. |

IOC enrichment for IPs, domains and hashes: `scripts/ioc_enrich.py`.

## Repository

| Path | Contents |
| --- | --- |
| [docker/](docker/) | Pointer to the official Wazuh 4.14.11 single-node Compose stack |
| [wazuh/](wazuh/) | Agent `ossec.conf` snippets, custom detection and tuning rules, exclusion list |
| [sysmon/sysmonconfig.xml](sysmon/sysmonconfig.xml) | Lab Sysmon configuration |
| [scripts/ioc_enrich.py](scripts/ioc_enrich.py) | VirusTotal and AbuseIPDB enrichment |
| [scripts/export_access_roster.py](scripts/export_access_roster.py) | Linux account, group and last-logon export |
| [scripts/Export-AccessRoster.ps1](scripts/Export-AccessRoster.ps1) | Windows local or AD account, group and last-logon export |
| [playbooks/](playbooks/) | Endpoint containment, alert tuning, IAM access review |
| [templates/incident-ticket.md](templates/incident-ticket.md) | Incident ticket (findings, logs, analysis, containment, escalation) |
| [templates/access-review.md](templates/access-review.md) | Access review (anomalies, unauthorised activity, SoD conflicts) |
| [templates/access-request-review.md](templates/access-request-review.md) | User access request and policy checklist |
| [templates/access-roster.csv](templates/access-roster.csv) | Empty roster in the export schema |
| [docs/use-case-notes.md](docs/use-case-notes.md) | Detection use cases and alert-tuning examples |
| [docs/lab-access-policy.md](docs/lab-access-policy.md) | Lab access policy used during reviews |

## How to start

Wazuh: set `vm.max_map_count=262144`, then follow [docker/README.md](docker/README.md). Merge the snippets under [wazuh/](wazuh/) into the manager or agent `ossec.conf` as noted in each file. Copy [wazuh/lists/tuning-exclusions](wazuh/lists/tuning-exclusions) to `/var/ossec/etc/lists/tuning-exclusions` on the manager.

Sysmon on the Windows 11 host:

```text
sysmon64.exe -accepteula -i sysmonconfig.xml
```

IOC enrichment (keys from the environment only):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
set -a && source .env && set +a   # copy .env.example to .env first
python3 scripts/ioc_enrich.py <ip-or-domain-or-hash>
```

Linux access roster:

```bash
python3 scripts/export_access_roster.py --output roster.csv
```

Windows or AD access roster (on the Windows host):

```powershell
# AD credentials, if needed, come from AD_SERVER, AD_USERNAME and AD_PASSWORD in the environment.
.\scripts\Export-AccessRoster.ps1 -OutputPath roster.csv
.\scripts\Export-AccessRoster.ps1 -ActiveDirectory -OutputPath roster-ad.csv
```

Tickets, use-case notes and access-review forms live under [templates/](templates/) and [docs/](docs/). Copy a template for each case. Do not invent values.

MIT License.
