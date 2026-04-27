# Contributing to This Repository

This repository is a living document. As the engagement with Northstar Electric grows, so will this codebase.

## Conventions

- All Python scripts follow the Extract → Transform → Load pattern
- Every script has a module-level docstring explaining purpose, usage, and upgrade path
- Pipeline stages are clearly separated with comments
- Log output uses INFO for normal operations, WARNING for actionable alerts, ERROR for failures
- All file I/O uses `pathlib.Path` for cross-platform compatibility

## Branching

- `main` — stable, production-ready code
- `dev` — active development
- Feature branches: `feature/job-costing-v2`, `feature/kafka-integration`, etc.

## Adding a New Pipeline

1. Copy the structure of an existing script in `scripts/`
2. Add an entry to `docs/skill-crosswalk.md` explaining what business problem it solves
3. Add a section to `docs/roadmap.md` for when it should be deployed

## Version Control Philosophy

Every change is tracked. Every deployment is documented. This is the same discipline applied at Coastal Community Bank (SAS Viya change management from 0% to 100%) and Optum (source control introduction for SAS scripts). The goal is that any future hire can pick this up and run it.

---

*"The value of a system is inversely proportional to how much it depends on one person knowing how it works."*
