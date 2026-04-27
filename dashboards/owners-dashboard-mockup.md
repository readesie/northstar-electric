# Owner's Dashboard — Mockup & Specification

## The Monday Morning Report

**Delivery:** Email, every Monday at 6:00 AM  
**Format:** HTML email (readable on phone) + attached CSV for drilling in  
**Login required:** None  
**Build time:** ~2 weeks once data sources are mapped  

---

## Dashboard Layout

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 ✦ OHIO ELECTRIC SERVICES — WEEKLY PULSE
 Week of [DATE]               Generated: Monday 6:00 AM
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

 CONTRACTING DIVISION
 ─────────────────────────────────────────────
 Jobs completed last week:        12
 Jobs currently open:             8
 Jobs opened this week:           5

 Avg job margin (last 30 days):   24.3%  ▲ +1.2% vs prior period
 Over-budget jobs (last 30 days): 2      (Job #4417, Job #4389)

 Crew utilization (last week):
   Crew A: ████████░░  82%
   Crew B: ██████░░░░  61%
   Crew C: █████████░  90%

 ─────────────────────────────────────────────
 RETAIL ELECTRIC
 ─────────────────────────────────────────────
 Active customer accounts:        143
 Contracts expiring (90 days):    11
 Contracts expiring (30 days):    🔴 3  — CALL THIS WEEK

 Avg margin spread (this week):   3.8¢/kWh
 Compressed spreads (<2¢):        0

 ─────────────────────────────────────────────
 VENDOR / MATERIALS
 ─────────────────────────────────────────────
 Last week's PO spend:            $12,440
 Top material price change:       Copper wire +4.2% vs last month

 ─────────────────────────────────────────────
 ⚠  ACTION ITEMS (requires your attention)
 ─────────────────────────────────────────────
  1. 🔴 Call 3 expiring customers: [Acme Corp], [Riverside LLC], [Oak Park]
  2. Review Job #4417 — actuals exceeded estimate by 18%
  3. Crew B at 61% — check scheduling for this week

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 Full detail: attached spreadsheet
 Questions: reply to this email or call Reade
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## Design Principles

**1. Inbox, not login.**  
The owner should not have to go somewhere to see this. It comes to him. This principle is borrowed directly from the C-suite summary format invented at CrossUSA in 2011 — still in use at multiple organizations today.

**2. Action items are explicit.**  
The report doesn't just present data. It tells the owner what requires human attention. Everything else is informational. This distinction matters: information overload is as bad as no information.

**3. Trends, not just snapshots.**  
Every key metric shows directional movement vs. the prior period. A margin of 24.3% means more when you know it was 23.1% last week.

**4. Red/Amber/Yellow for triage.**  
Color-coded urgency is visible at a glance on a phone screen. The owner should be able to read this dashboard in 90 seconds on a Monday morning and know exactly what needs attention.

**5. No jargon.**  
This is a business owner's report, not an analyst's report. Every metric is labeled in plain language. "Avg job margin" not "blended gross margin %" — same number, different audience.

---

## Technical Implementation

**v1 (Phase 2 — 30 days after data inventory):**
- Python script reads from CSV exports (QuickBooks, dispatch system, spreadsheets)
- Generates HTML email using Jinja2 template
- Sends via SMTP (Gmail or business email) using Python `smtplib`
- Scheduled via cron (Linux) or Windows Task Scheduler
- Monthly cost: ~$0

**v2 (Phase 3 — if warranted):**
- Replace CSV reads with database queries (MySQL or SQLite)
- Add Power BI embedded link for drill-down
- Add historical trend sparklines
- Consider moving to Airflow for scheduling with retry logic

---

## What the Owner Needs to Provide (Phase 1 interview questions)

- What do you look at first every Monday morning?
- What question do you dread not knowing the answer to?
- What would make you feel like the week is under control before 8 AM?
- What format do you prefer — email, text, or a page you check?
- Who else should see this report? (Operations manager? Bookkeeper?)

The answers to these questions define v1. Everything else is Phase 2.
