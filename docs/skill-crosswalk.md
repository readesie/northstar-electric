# Skill Crosswalk: Résumé → Northstar Electric

This document maps specific résumé evidence to specific Northstar Electric business problems. It is designed to be shared with the business owner as a conversation starter.

---

## Core Mapping

| Résumé Evidence | OES Problem It Solves |
|---|---|
| 25+ years SAS/SQL ETL, time-series ETL at CrossUSA | Job cost actuals pipeline; rate trend monitoring |
| Automated 80+ periodic reports at Coastal Community Bank | Replace manual reporting; owner's Monday dashboard |
| Increased system availability 75%→90%+ at Coastal | Reliable, always-on data infrastructure — not a project, a system |
| 2-year revenue 10x at Optum via automation project | Frame data engineering as a business investment, not IT overhead |
| Invented C-suite summary report format (2011, still in use) | Weekly owner dashboard that tells the story of the week |
| Wells Fargo: 50% production cost reduction via automation | Reduce time spent on manual reporting and reconciliation |
| MIT cert: Kafka, NiFi, REST APIs, real-time streaming | Retail electric rate monitoring; real-time margin dashboard |
| MIT cert: Machine learning (scikit-learn, LSTM) | Customer churn prediction; renewal timing model |
| Power BI at Delta Dental + Coastal Community Bank | Visual dashboards for owner and operations manager |
| RCA discipline built from 0% at Coastal | When a job goes over budget or a customer churns, know why |
| BCP/DR planning at Optum | Business continuity planning for data systems |
| MySQL, MSSQL, MongoDB | Meets the business where its data already lives |
| Python (Pandas, NumPy, PySpark) | Modern, maintainable ETL pipelines that any future hire can run |
| IoT/MQTT/ThingsBoard | Smart meter data ingestion if retail electric side deploys IoT |
| Change management, source control, version control | Every pipeline is documented, versioned, and reversible |
| Lead/onboard/train analysts at every role | When it's time to hire, I can build the team and the runbooks |

---

## The Problems Northstar Electric Almost Certainly Has Right Now

These are educated guesses based on how businesses of this type and size typically operate. Each one is a conversation starter.

### "We don't really know which jobs are most profitable."
*Symptom:* Job pricing is based on experience and markup. There's no systematic close-out analysis. Some jobs feel profitable; others feel like they barely broke even.
*Data fix:* Job cost ETL. Estimate vs. actual per job, aggregated by job type, customer, crew, and season.

### "Renewals happen because we remember to call, not because a system tells us to."
*Symptom:* Customer contract renewals are tracked mentally or in a spreadsheet. Occasionally someone slips through.
*Data fix:* Customer renewal pipeline. 90/60/30-day automated alerts. Never lose a renewal to a reminder failure.

### "Materials costs have gotten wild and we're not sure our pricing has kept up."
*Symptom:* Copper, conduit, breaker panels — prices have swung hard. Job margins may have compressed without anyone noticing at the aggregate level.
*Data fix:* Purchase order history ETL. Price per unit over time by material type. Margin impact model.

### "I don't have time to look at all the numbers every week."
*Symptom:* The owner reviews financials periodically but doesn't have a weekly operational pulse — utilization, job pipeline, retail customer health.
*Data fix:* Monday morning owner dashboard. One page. Delivered to inbox. No login required.

### "When someone leaves, they take a lot of knowledge with them."
*Symptom:* Processes live in people's heads. SOPs are informal or nonexistent. If a key person leaves, recovery is painful.
*Data fix:* Document everything. Build runbooks. Make processes reproducible. This is change management discipline — the same thing that took Coastal Community Bank from no RCA tracking to 100%.

---

## What I Am Not (Honest Scope-Setting)

- I am not an electrician and cannot help on the field operations side directly
- I am not a QuickBooks consultant, though I can integrate with QuickBooks data exports
- I am not a full-time IT department — I'm a data engineering resource. Networking, hardware, and field tech support are separate

The goal is to build something that runs itself as much as possible, so the data infrastructure doesn't become another dependency on one person's availability.
