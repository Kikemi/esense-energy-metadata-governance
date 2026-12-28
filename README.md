# Energy SME | Enterprise Metadata Governance & Lineage

**eSense Solutions · Portfolio case study**  
**Martins Gani Joseph — Data Governance Consultant, CDMP**  
**Reported engagement period:** June–December 2023 (approximately six months)  
**Client:** anonymised energy-sector SME

[Open the interactive metadata workspace](docs/index.html) · [Case study](governance/01_case_study.md) · [Architecture & lineage](governance/03_architecture_and_lineage.md) · [Run the demo](#run-locally)

> **Evidence and confidentiality:** This repository is a public-safe reconstruction of a consultancy engagement described by the consultant, not a delivery of original client documents. The original scope and role are self-reported. Every record, role assignment, architecture detail, artefact, value and metric in the runnable demonstration is illustrative unless specifically stated otherwise. No client data, credentials, screenshots, identifiable names or production access are included. No client KPI, deployment outcome or endorsement is claimed. The CDMP credential is a current professional credential, not represented as held in 2023.

## Executive overview

An energy SME needs reliable information across customer service, operations, sales, the workforce, product management and supplier procurement. The engagement's reported scope included addressing inconsistent data definitions, weak ownership, siloed information, limited lineage, inconsistent reporting, data quality, compliance support and fragmented metadata management. The portfolio demonstrates a practical response: discover assets, define business meaning, assign accountable roles, document flows, govern metadata and prepare evidence for operational reporting.

| Governance deliverable | What this repository demonstrates |
|---|---|
| Asset inventory and catalogue | Search-ready descriptions, source, business domain, ownership, classification, criticality and refresh expectations |
| Business and technical dictionary | Column definitions, types, keys, nullability, reference relationships, CDE designation and validation rules |
| Business glossary | Terms, definitions, proposed accountable roles and links to attributes |
| Business and system lineage | Business activities and source-to-consumption flow, plus source-to-target mappings for two implemented reporting transformations |
| Stewardship and quality | Ownership register, role-based RACI, quality checks, escalation and metadata change control |
| Technical evidence | Runnable database generator, independent technical metadata extract, SQL discovery templates, reports and tests |

## Repository map

| Path | Purpose |
|---|---|
| [governance/](governance/) | Case study, charter/scope, architecture, standards, stewardship workflow, Purview approach, change and quality procedures, risk and implementation roadmap |
| [metadata/](metadata/) | Data catalogue, dictionary, glossary, CDEs, ownership register, lineage, mapping and rules in CSV/JSON |
| [data/](data/) | Deterministic synthetic SQLite database (all data fictional) |
| [sql/](sql/) | Runnable SQLite schema and analysis, unexecuted SQL Server discovery template |
| [scripts/](scripts/) | Generator and read-only metadata extraction |
| [outputs/](outputs/) | Demonstration quality evidence and Power BI-ready extracts |
| [docs/](docs/) | Dependency-free interactive catalogue, dictionary, glossary and lineage portal (GitHub Pages compatible) |
| [tests/](tests/) | Automated checks for catalogue correctness, constraints, lineage and reporting |
| [.github/workflows/](.github/workflows/) | Rebuild and test automation |

## Demonstration coverage

The generated dataset contains **12 tables, 2 reporting views, 69 fields, 44 proposed critical data elements, 1,541 fictional source records, six data domains and 11 quality/reconciliation checks**. These are reproducible counts for this portfolio, not results from the 2023 client engagement. Check [demo_summary.json](outputs/demo_summary.json) for the generated results.

## Technology and implementation boundary

The consultant reports using Microsoft Purview, Excel, SQL Server, Power BI, Python, SharePoint, Jira and Confluence on the engagement. The public recreation runs locally with **Python 3.10+ and SQLite**; CSVs can be opened in Excel or imported into Power BI. The SQL Server query is an adaptation template. The Purview scanning, SharePoint approvals, Jira issue workflow and system integrations are design documentation, not live tenant deployments. The browser application is a custom demonstration, not a Microsoft interface.

## Run locally

No third-party packages, account, API key or network access are required:

```bash
python scripts/build_demo.py
python scripts/extract_metadata.py
python -m unittest discover -s tests -v
python -m http.server 8000 --directory docs
```

Open http://localhost:8000. Alternatively open `docs/index.html` directly in a modern browser. Search assets and fields, filter catalogue by domain, inspect business glossary, trace system relationships, and review quality check results. The generator overwrites only its own generated assets and synthetic database. Review the SQLite database in DB Browser for SQLite and use `sql/03_demo_analysis.sql`.

## Power BI demonstration

Import `outputs/monthly_consumption.csv` and `outputs/monthly_sales.csv` as separate fact-like aggregates. Treat `report_month` as a date by appending the first day of the month. Use kWh and CAD measures separately; the two views have different grains. For model and measure guidance see [reporting handover](governance/09_reporting_handover.md). No PBIX file or deployment is claimed.

## Publish to GitHub

1. Create a **new** repository, e.g. `esense-energy-metadata-governance`.
2. Extract this archive and enter the top-level project folder. Review confidentiality and individual claims before publishing.
3. In your Git terminal:

```bash
git init
git add .
git commit -m "Add anonymised energy metadata governance portfolio demonstration"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/esense-energy-metadata-governance.git
git push -u origin main
```

4. For the portal, go to repository **Settings → Pages**. Select **Deploy from a branch**, `main`, `/docs`, and save. If Pages is not available on your chosen repository visibility/plan, run the portal locally instead.
5. Link the live Pages URL in your GitHub repository description and professional portfolio after deployment.

## Professional capabilities evidenced

Metadata discovery and enrichment; business vocabulary; critical data elements; conceptual lineage and transformation documentation; ownership/stewardship; classification and protection; SQL-based metadata extraction; data quality and reconciliation; report handover; governance operating model and change management. Evidence of actual historic delivery should be supported separately with authorised references or redacted originals, where available.

**Consultancy:** eSense Solutions | [esensesolutions.com](https://esensesolutions.com)
