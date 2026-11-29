#!/usr/bin/env python3
"""Export Linux local accounts, groups and last-logon times to a CSV roster.

The CSV schema matches templates/access-roster.csv and the Windows exporter
in scripts/Export-AccessRoster.ps1. This script reads only local files or
the lastlog(8) command. It does not use API keys or directory credentials.

Optional path flags exist so the parser can be tested against copies of
/etc/passwd, /etc/group and a lastlog text dump.
"""

from __future__ import annotations

import argparse
import csv
import shutil
import subprocess
import sys
from pathlib import Path

CSV_FIELDS = [
    "host",
    "source",
    "account",
    "uid_or_sid",
    "account_type",
    "enabled",
    "shell_or_description",
    "groups",
    "last_logon",
    "notes",
]

NEVER_LOGGED_IN_MARKERS = ("**never logged in**", "never logged in")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Export Linux local users, groups and last-logon times to CSV."
    )
    parser.add_argument(
        "-o",
        "--output",
        default="-",
        help="Output CSV path, or - for stdout (default: -)",
    )
    parser.add_argument(
        "--host",
        default="",
        help="Value for the host column (default: the local hostname)",
    )
    parser.add_argument(
        "--passwd",
        type=Path,
        default=Path("/etc/passwd"),
        help="passwd file to read (default: /etc/passwd)",
    )
    parser.add_argument(
        "--group",
        type=Path,
        default=Path("/etc/group"),
        help="group file to read (default: /etc/group)",
    )
    parser.add_argument(
        "--min-uid",
        type=int,
        default=1000,
        help="Ignore accounts with UID below this value (default: 1000)",
    )
    parser.add_argument(
        "--include-system",
        action="store_true",
        help="Include system accounts with UID below --min-uid",
    )
    parser.add_argument(
        "--include-root",
        action="store_true",
        help="Always include the root account",
    )
    parser.add_argument(
        "--lastlog-text",
        type=Path,
        default=None,
        help="Pre-captured lastlog(8) text dump. If omitted, lastlog is run.",
    )
    parser.add_argument(
        "--no-lastlog",
        action="store_true",
        help="Skip last-logon lookup",
    )
    return parser.parse_args(argv)


def local_hostname() -> str:
    try:
        return Path("/etc/hostname").read_text(encoding="utf-8").strip().splitlines()[0]
    except OSError:
        import socket

        return socket.gethostname()


def parse_passwd(path: Path) -> list[dict[str, str]]:
    accounts: list[dict[str, str]] = []
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not raw or raw.startswith("#"):
            continue
        parts = raw.split(":")
        if len(parts) < 7:
            continue
        name, _pw, uid_s, gid_s, gecos, _home, shell = parts[:7]
        accounts.append(
            {
                "account": name,
                "uid_or_sid": uid_s,
                "primary_gid": gid_s,
                "shell_or_description": shell,
                "gecos": gecos,
            }
        )
    return accounts


def parse_groups(path: Path) -> tuple[dict[str, str], dict[str, list[str]]]:
    """Return (gid -> group name, account -> extra group names)."""
    gid_to_name: dict[str, str] = {}
    membership: dict[str, list[str]] = {}
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not raw or raw.startswith("#"):
            continue
        parts = raw.split(":")
        if len(parts) < 4:
            continue
        name, _pw, gid, members = parts[0], parts[1], parts[2], parts[3]
        gid_to_name[gid] = name
        for member in members.split(","):
            member = member.strip()
            if not member:
                continue
            membership.setdefault(member, []).append(name)
    return gid_to_name, membership


def groups_for(
    account: str,
    primary_gid: str,
    gid_to_name: dict[str, str],
    membership: dict[str, list[str]],
) -> str:
    names: list[str] = []
    primary = gid_to_name.get(primary_gid)
    if primary:
        names.append(primary)
    for extra in membership.get(account, []):
        if extra not in names:
            names.append(extra)
    return ";".join(names)


def parse_lastlog_text(text: str) -> dict[str, str]:
    """Parse lastlog(8) text. Latest column is used when present."""
    last: dict[str, str] = {}
    lines = text.splitlines()
    if not lines:
        return last
    # Skip the header if the first column looks like "Username"
    start = 1 if lines[0].lower().startswith("username") else 0
    for line in lines[start:]:
        if not line.strip():
            continue
        account = line.split(None, 1)[0]
        lowered = line.lower()
        if any(marker in lowered for marker in NEVER_LOGGED_IN_MARKERS):
            last[account] = ""
            continue
        # lastlog: Username, Port, From, Latest. Latest starts around col 44
        # on many systems, but spacing varies, so take the remainder after
        # the first field and try to drop Port / From when they look like
        # short tokens. Prefer a timestamp-like tail.
        remainder = line[len(account) :].strip()
        last[account] = _lastlog_timestamp(remainder)
    return last


def _lastlog_timestamp(remainder: str) -> str:
    if not remainder:
        return ""
    # Typical: "pts/0    192.168.1.10    Sun Nov 29 10:00:00 +0530 2026"
    # or:      "tty1                      Fri Nov  7 08:15:01 +0530 2026"
    parts = remainder.split()
    # Find a weekday token and take from there to the end.
    weekdays = {"sun", "mon", "tue", "wed", "thu", "fri", "sat"}
    for idx, token in enumerate(parts):
        if token[:3].lower() in weekdays:
            return " ".join(parts[idx:])
    return remainder


def run_lastlog() -> dict[str, str]:
    binary = shutil.which("lastlog")
    if not binary:
        return {}
    try:
        completed = subprocess.run(
            [binary],
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        return {}
    if completed.returncode != 0:
        return {}
    return parse_lastlog_text(completed.stdout)


def account_enabled(shell: str) -> str:
    locked_shells = {
        "/usr/sbin/nologin",
        "/sbin/nologin",
        "/bin/false",
        "/usr/bin/false",
    }
    return "no" if shell in locked_shells else "yes"


def should_include(
    account: dict[str, str],
    min_uid: int,
    include_system: bool,
    include_root: bool,
) -> bool:
    try:
        uid = int(account["uid_or_sid"])
    except ValueError:
        return False
    if account["account"] == "root" and include_root:
        return True
    if include_system:
        return True
    # Skip nobody / nfsnobody class accounts (UID 65534) by default.
    if uid >= 65534:
        return False
    return uid >= min_uid


def build_rows(args: argparse.Namespace) -> list[dict[str, str]]:
    host = args.host or local_hostname()
    accounts = parse_passwd(args.passwd)
    gid_to_name, membership = parse_groups(args.group)
    last_map: dict[str, str] = {}
    lastlog_notes = ""
    if not args.no_lastlog:
        if args.lastlog_text is not None:
            last_map = parse_lastlog_text(
                args.lastlog_text.read_text(encoding="utf-8", errors="replace")
            )
        else:
            last_map = run_lastlog()
            if not last_map:
                lastlog_notes = "lastlog unavailable"

    rows: list[dict[str, str]] = []
    for account in accounts:
        if not should_include(
            account, args.min_uid, args.include_system, args.include_root
        ):
            continue
        notes = lastlog_notes
        last_logon = last_map.get(account["account"], "")
        rows.append(
            {
                "host": host,
                "source": "linux-local",
                "account": account["account"],
                "uid_or_sid": account["uid_or_sid"],
                "account_type": "user",
                "enabled": account_enabled(account["shell_or_description"]),
                "shell_or_description": account["shell_or_description"],
                "groups": groups_for(
                    account["account"],
                    account["primary_gid"],
                    gid_to_name,
                    membership,
                ),
                "last_logon": last_logon,
                "notes": notes,
            }
        )
    rows.sort(key=lambda row: (int(row["uid_or_sid"]) if row["uid_or_sid"].isdigit() else 0, row["account"]))
    return rows


def write_rows(rows: list[dict[str, str]], output: str) -> None:
    if output == "-":
        handle = sys.stdout
        close = False
    else:
        handle = open(output, "w", encoding="utf-8", newline="")
        close = True
    try:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    finally:
        if close:
            handle.close()


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        rows = build_rows(args)
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    write_rows(rows, args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
