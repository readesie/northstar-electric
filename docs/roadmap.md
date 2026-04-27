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
*Goal: Deliver the first visible value.*

### Activities
- Build the Owner's Dashboard v1 — pulling from the highest-signal data sources identified in Phase 1
- Automate one report the owner or a staff member currently builds manually (saves real time immediately)
- Stand up basic data infrastructure: Python environment, MySQL or SQLite staging database, scheduled job runner (cron or Airflow lightweight)
- Document everything: every pipeline has a runbook, every scheduled job has a description

### Deliverables
- **Owner's Dashboard v1**: delivered to inbox every Monday morning, no login required
- **First Automated Report**: the one that saves someone 30–60 minutes per week
- **Infrastructure Runbook**: how to restart anything, what to do when something breaks

### Success Criteria
The owner reads the Monday dashboard and says: *"I didn't know that."* or *"I knew that, but now I don't have to think to know it."*

---

## Phase 3: Navigate (Days 61–90)
*Goal: Turn the single win into a system.*

### Activities
- Job costing pipeline: estimates → actuals → margin report → automated weekly summary
- Customer renewal alerts: 90/60/30-day pipeline for retail electric customer contracts
- First RCA: pick one job that went over budget and trace it back through the data
- Power BI dashboard standing up (if the owner wants visual exploration vs. email delivery)
- Retrospective: what worked, what didn't, what's next

### Deliverables
- **Job Cost ETL Pipeline**: running weekly, feeding the owner dashboard
- **Customer Renewal Alert System**: automated emails when accounts hit 90/60/30-day windows
- **First Written RCA**: one over-budget job, fully traced, with a recommendation
- **Phase 4 Proposal**: what the next 90 days should look like

### Success Criteria
The owner can answer *"Which job types are most profitable?"* by looking at a dashboard instead of thinking about it.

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
