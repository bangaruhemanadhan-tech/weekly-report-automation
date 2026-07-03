"""
Weekly Ticket & Quota Report Automation
------------------------------------------
Reads open support ticket data, cross-references each ticket's associated
quota usage, and generates a weekly summary report — replacing what would
otherwise be a manual weekly pull-and-email process.

This is a from-scratch, portfolio-safe recreation of a common support-ops
automation pattern: scheduled data pull -> merge/analyze -> report ->
distribute. No proprietary code, internal tool names, or credentials are
used anywhere in this project.

Usage:
    python weekly_report.py                 # uses sample_tickets.csv + sample_quota.csv
    python weekly_report.py tickets.csv quota.csv
"""

import csv
import sys
from datetime import datetime, timezone

DEFAULT_TICKETS_FILE = "sample_tickets.csv"
DEFAULT_QUOTA_FILE = "sample_quota.csv"
OUTPUT_REPORT = "weekly_report.csv"


def load_csv(filepath: str) -> list:
    with open(filepath, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build_report(tickets: list, quota_records: list) -> list:
    """Merge open tickets with their account's current quota usage."""
    quota_by_account = {q["account_id"]: q for q in quota_records}

    report_rows = []
    for ticket in tickets:
        account_id = ticket.get("account_id", "")
        quota = quota_by_account.get(account_id, {})

        usage_pct = ""
        if quota.get("quota_limit") and quota.get("quota_used"):
            try:
                usage_pct = f"{(float(quota['quota_used']) / float(quota['quota_limit'])) * 100:.1f}%"
            except (ValueError, ZeroDivisionError):
                usage_pct = "N/A"

        report_rows.append({
            "ticket_id": ticket.get("ticket_id", ""),
            "account_id": account_id,
            "ticket_status": ticket.get("status", ""),
            "opened_date": ticket.get("opened_date", ""),
            "quota_limit": quota.get("quota_limit", "N/A"),
            "quota_used": quota.get("quota_used", "N/A"),
            "usage_pct": usage_pct,
            "flag": "NEAR LIMIT" if usage_pct and usage_pct != "N/A" and float(usage_pct.rstrip("%")) >= 85 else "",
        })

    return report_rows


def write_report(rows: list):
    fieldnames = ["ticket_id", "account_id", "ticket_status", "opened_date",
                  "quota_limit", "quota_used", "usage_pct", "flag"]
    with open(OUTPUT_REPORT, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def print_summary(rows: list):
    total = len(rows)
    near_limit = sum(1 for r in rows if r["flag"] == "NEAR LIMIT")
    print(f"\nWeekly Report Summary — generated {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
    print(f"Total open tickets: {total}")
    print(f"Accounts near quota limit (>=85%): {near_limit}\n")

    print(f"{'Ticket':<10} {'Account':<10} {'Status':<12} {'Usage':<8} Flag")
    print("-" * 60)
    for r in rows:
        print(f"{r['ticket_id']:<10} {r['account_id']:<10} {r['ticket_status']:<12} {r['usage_pct']:<8} {r['flag']}")


def main():
    tickets_file = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_TICKETS_FILE
    quota_file = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_QUOTA_FILE

    tickets = load_csv(tickets_file)
    quota_records = load_csv(quota_file)

    rows = build_report(tickets, quota_records)
    write_report(rows)
    print_summary(rows)

    print(f"\nFull report saved to {OUTPUT_REPORT}")


if __name__ == "__main__":
    main()
