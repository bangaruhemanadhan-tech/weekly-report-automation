# Weekly Ticket & Quota Report Automation

Merges open support ticket data with account quota usage to generate a weekly summary report — replacing what would otherwise be a manual weekly pull-and-share process.

## Problem it solves

Support teams often need a weekly view of which open tickets belong to accounts approaching their usage limits, so at-risk accounts get proactive attention before they escalate. Pulling and cross-referencing this by hand every week doesn't scale and is easy to skip when things get busy.

## How it works

1. Loads open ticket data and account quota data (CSV in this demo — swap for an API call in production)
2. Merges them by account ID
3. Calculates usage percentage per account and flags anything at or above 85%
4. Outputs a clean summary report (console + CSV) ready to share with stakeholders

This mirrors a real weekly ops reporting pattern: **scheduled pull → merge/analyze → flag risks → distribute report**.

## Tech stack

Python 3, standard library only (`csv`, `datetime`) — no external dependencies.

## How to run it

```bash
python weekly_report.py                          # uses included sample data
python weekly_report.py tickets.csv quota.csv     # use your own data
```

## Example output

```
Weekly Report Summary — generated 2026-07-03 10:24 UTC
Total open tickets: 5
Accounts near quota limit (>=85%): 3

Ticket     Account    Status       Usage    Flag
------------------------------------------------------------
T-2001     ACC-1001   Open         92.0%    NEAR LIMIT
T-2003     ACC-1003   Open         92.5%    NEAR LIMIT
```

## What I'd build next

- Deploy on a weekly Lambda/EventBridge schedule
- Pull ticket and quota data from live APIs instead of CSV
- Auto-email the report to stakeholders every Thursday morning
- Store historical reports in S3 to track usage trends over time

---
*Note: this project is an original, from-scratch implementation built to demonstrate the automation pattern, using synthetic sample data. It contains no proprietary code or internal systems.*
