# Requires PowerShell 5.1 or later.
# Export local Windows or Active Directory accounts, groups and last-logon
# times to a CSV roster for IAM access reviews.
#
# By default, exports local users and groups on the current host.
# Use -ActiveDirectory to query AD. When AD_USERNAME and AD_PASSWORD are set
# in the environment, they are used with optional AD_SERVER. Otherwise the
# current session is used. Credentials are never written to the CSV or to
# standard output.

[CmdletBinding()]
param(
    [Parameter(Mandatory = $false)]
    [string]$OutputPath = "roster.csv",

    [Parameter(Mandatory = $false)]
    [string]$HostName = $env:COMPUTERNAME,

    [Parameter(Mandatory = $false)]
    [switch]$ActiveDirectory
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Get-AdCredentialFromEnv {
    $user = [Environment]::GetEnvironmentVariable("AD_USERNAME")
    $pass = [Environment]::GetEnvironmentVariable("AD_PASSWORD")
    if ([string]::IsNullOrWhiteSpace($user) -or [string]::IsNullOrWhiteSpace($pass)) {
        return $null
    }
    $secure = ConvertTo-SecureString -String $pass -AsPlainText -Force
    return New-Object System.Management.Automation.PSCredential ($user, $secure)
}

function Get-GroupString {
    param([string[]]$Names)
    if (-not $Names) {
        return ""
    }
    return ($Names | Where-Object { $_ } | Select-Object -Unique) -join ";"
}

function Export-LocalRoster {
    param([string]$Computer)

    $membership = @{}
    foreach ($group in Get-LocalGroup) {
        try {
            $members = Get-LocalGroupMember -Group $group.Name -ErrorAction Stop
        }
        catch {
            continue
        }
        foreach ($member in $members) {
            $key = $member.Name
            if (-not $membership.ContainsKey($key)) {
                $membership[$key] = New-Object System.Collections.Generic.List[string]
            }
            $membership[$key].Add($group.Name)
        }
    }

    $rows = @()
    foreach ($user in Get-LocalUser) {
        $keys = @(
            $user.Name,
            "$Computer\$($user.Name)",
            $user.Sid.Value
        )
        $groups = New-Object System.Collections.Generic.List[string]
        foreach ($key in $keys) {
            if ($membership.ContainsKey($key)) {
                foreach ($groupName in $membership[$key]) {
                    if (-not $groups.Contains($groupName)) {
                        $groups.Add($groupName)
                    }
                }
            }
        }

        $last = ""
        if ($null -ne $user.LastLogon) {
            $last = $user.LastLogon.ToString("yyyy-MM-ddTHH:mm:ss")
        }

        $rows += [pscustomobject]@{
            host                  = $Computer
            source                = "windows-local"
            account               = $user.Name
            uid_or_sid            = $user.Sid.Value
            account_type          = "user"
            enabled               = $(if ($user.Enabled) { "yes" } else { "no" })
            shell_or_description  = $user.Description
            groups                = Get-GroupString -Names $groups.ToArray()
            last_logon            = $last
            notes                 = ""
        }
    }
    return $rows
}

function Export-AdRoster {
    param([string]$Computer)

    if (-not (Get-Module -ListAvailable -Name ActiveDirectory)) {
        throw "The ActiveDirectory module is not installed on this host."
    }
    Import-Module ActiveDirectory -ErrorAction Stop

    $params = @{
        Filter     = "*"
        Properties = @("LastLogonDate", "MemberOf", "Enabled", "Description", "SamAccountName", "SID")
    }
    $server = [Environment]::GetEnvironmentVariable("AD_SERVER")
    if (-not [string]::IsNullOrWhiteSpace($server)) {
        $params["Server"] = $server
    }
    $credential = Get-AdCredentialFromEnv
    if ($null -ne $credential) {
        $params["Credential"] = $credential
    }

    $rows = @()
    foreach ($user in Get-ADUser @params) {
        $groupNames = @()
        if ($user.MemberOf) {
            foreach ($dn in $user.MemberOf) {
                if ($dn -match "^CN=([^,]+),") {
                    $groupNames += $Matches[1]
                }
                else {
                    $groupNames += $dn
                }
            }
        }

        $last = ""
        if ($null -ne $user.LastLogonDate) {
            $last = $user.LastLogonDate.ToString("yyyy-MM-ddTHH:mm:ss")
        }

        $rows += [pscustomobject]@{
            host                  = $(if ($server) { $server } else { $Computer })
            source                = "windows-ad"
            account               = $user.SamAccountName
            uid_or_sid            = $user.SID.Value
            account_type          = "user"
            enabled               = $(if ($user.Enabled) { "yes" } else { "no" })
            shell_or_description  = $user.Description
            groups                = Get-GroupString -Names $groupNames
            last_logon            = $last
            notes                 = ""
        }
    }
    return $rows
}

if ($ActiveDirectory) {
    $result = Export-AdRoster -Computer $HostName
}
else {
    $result = Export-LocalRoster -Computer $HostName
}

$result |
    Select-Object host, source, account, uid_or_sid, account_type, enabled, shell_or_description, groups, last_logon, notes |
    Export-Csv -Path $OutputPath -NoTypeInformation -Encoding UTF8

Write-Output "Wrote $($result.Count) row(s) to $OutputPath"
