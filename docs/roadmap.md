# 90-Day North Star Roadmap

## Philosophy

Don't boil the ocean. Pick the highest-value, lowest-disruption win first. Prove the model. Then expand.

This roadmap is designed to be executed with minimal disruption to ongoing operations. No new software licenses are required in Phase 1. No changes to existing workflows are required until Phase 2. The business keeps running exactly as it does today while the data layer gets built underneath it.

---

## Phase 1: Listen (Days 1–30)
*Goal: Understand before you build.*

### Activities
- Shadow operations for 1–2 weeks: ride along on dispatches, sit in on customer calls, review a week of invoices
- Interview the owner: What do you wish you knew every Monday morning? What questions keep you up at night?
- Inventory every data source: QuickBooks, dispatch software, spreadsheets, email, any retail electric platform
- Map the data flow: where does data enter the business? Where does it go? Where does it die?
- Identify the single highest-value data problem (the "first win")

### Deliverables
- **Data Inventory Document**: every data source, format, update frequency, owner
- **First Win Selection**: one problem, one pipeline, one dashboard — scoped for 30-day delivery
- **Owner Interview Summary**: "Here's what I heard. Here's what I'd build first. Does this match what you'd want?"

### Success Criteria
The owner says: *"Yes, that's the thing I'd want to see first."*

---

## Phase 2: Light (Days 31–60)
*Goal: Deliver three fast wins that produce immediate, visible value.*

The three pipelines below were identified as the highest-ROI, lowest-disruption wins for a business of this type. Each one runs against a simple CSV export from QuickBooks or a spreadsheet — no new software required.

### Win 1: A/R Aging Report (Week 5)
**Why first:** Most electrical contractors are carrying 30–120 days of unpaid invoices without a clear picture of total exposure. The 90+ day bucket total is almost always a number the owner has never seen in one place. This pipeline produces that number in minutes and identifies chronic slow-pay customers by name.

**Deliverable:** `ar_aging.py` → weekly A/R aging report bucketed into Current / 31–60 / 61–90 / 90+ with chronic slow-payer flag list.

**Conversation starter:** *"Here's every open invoice, aged. Here's who owes you the most and for how long. Here's the total you'd have in the bank if everyone paid on time."*

---

### Win 2: Certification & License Tracker (Week 6)
**Why second:** A lapsed electrician's license or expired OSHA cert can mean a failed inspection, a voided insurance claim, or a state labor board fine — any of which costs more than this entire project. Most small contractors track this by memory or a sticky note. One missed renewal is a bad day.

**Deliverable:** `cert_tracker.py` → tiered alert report (EXPIRED / RED / AMBER / YELLOW / OK) for every employee credential, delivered by email before expiration windows hit.

**Conversation starter:** *"Two certifications are already expired. Eight expire within 30 days. Here's the list, sorted by urgency."*

---

### Win 3: Job Cost Close-Out (Week 7–8)
**Why third:** Electrical contractors win or lose jobs on the estimate, but rarely close the loop on whether the job was actually profitable. This pipeline joins estimates to actuals and flags every job that went over budget by more than 10%.

**Deliverable:** `job_cost_etl.py` → job profitability report by job type, with over-budget flag list and first RCA on the worst offender.

**Conversation starter:** *"Service calls are losing money on average. Here are the three that went most over budget and why."*

---

### Infrastructure (Throughout Phase 2)
- Python environment setup (one-time, ~1 hour)
- Scheduled task runner (cron or Windows Task Scheduler)
- Owner's Dashboard v1: Monday morning email pulling from all three pipelines
- Document everything: every pipeline has a runbook

### Success Criteria
The owner sees a number he didn't know, names a customer he needs to call, or avoids a compliance problem he didn't see coming.

---

## Phase 3: Navigate (Days 61–90)
*Goal: Extend into retail electric and build the full owner dashboard.*

### Activities
- Customer renewal pipeline: 90/60/30-day alert system for retail electric contracts
- Retail rate spread monitoring: margin dashboard by account tier and zone
- Power BI dashboard (if the owner wants visual drill-down vs. email delivery)
- Crew utilization tracking from scheduling data
- Retrospective: what worked, what didn't, what's next

### Deliverables
- **Customer Renewal Alert System**: no contract slips through uncontacted
- **Rate Spread Monitor**: alert when margin compresses below threshold
- **Owner's Dashboard v2**: all six pipelines feeding one Monday morning view
- **Phase 4 Proposal**: what the next 90 days should look like

### Success Criteria
The owner can answer *"Which job types are most profitable?"* and *"Which customers are about to leave?"* by looking at a dashboard instead of thinking about it.

---

## Beyond 90 Days (The Horizon)

Once the foundation is in place, the horizon expands:

- **Retail electric rate monitoring**: real-time margin dashboard using REST APIs and Kafka
- **Customer churn model**: ML-based scoring for which customers are most likely to leave
- **Materials price intelligence**: purchase order trend analysis and margin impact model
- **Crew utilization analytics**: scheduling efficiency, overtime flagging, rework tracking
- **Succession data layer**: documenting operational knowledge in structured, queryable form

None of this requires enterprise software. All of it can run on modest infrastructure — a cloud VM, a small database, Python, and Power BI. The total monthly infrastructure cost for a small business implementation of this stack is measured in tens of dollars, not thousands.

---

## Risk Mitigation

| Risk | Mitigation |
|---|---|
| Owner doesn't have time to engage | Front-load the listening phase; build for his inbox, not his calendar |
| Data is messier than expected | It always is. ETL experience means handling this without drama. |
| Staff resistance to new processes | Build things that help staff, not things that watch them |
| I build something only I can maintain | Every pipeline is documented, version-controlled, and designed for handoff |
| Business changes direction | Start with modular, low-dependency pipelines that can be swapped out |

---

*"The north star doesn't move. Plan around what's fixed, not what's uncertain."*
