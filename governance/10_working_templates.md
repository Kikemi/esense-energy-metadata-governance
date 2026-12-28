# Sample working templates

These are blank structures and fictional examples for adaptation, not original records.

## Stakeholder discovery

| Field | Capture |
|---|---|
| Interview / workshop reference | [Reference] |
| Business function and process | [Role/process] |
| Key decisions and reports | [Description] |
| Authoritative system | [Source and owner] |
| Definition / quality issues | [Evidence, not assumption] |
| Access, sensitivity and restrictions | [Approval requirements] |
| Proposed action | [Owner and due date] |
| Validation | [Reviewer and date] |

## Metadata change ticket

| Field | Example (fictional) |
|---|---|
| Ticket | DEMO-META-001 |
| Asset | meter_reading.quality_flag |
| Proposed change | Clarify Actual versus Estimated definition |
| Reason | Prevent conflation in monthly reporting |
| Downstream impact | vw_monthly_consumption.estimated_count |
| Owner/steward | Operations Manager / Metering Data Steward |
| State | Proposed — not approved |
| Approval and effective date | Pending |

## Data quality issue

| Field | Example (fictional) |
|---|---|
| Ticket | DEMO-DQ-001 |
| Rule | DQ05 |
| Issue | Duplicate meter/date occurrences (hypothetical) |
| Detection | SQL rule execution |
| Severity | Confirm with owner |
| Evidence | Exception output in authorised storage |
| Action | Investigate ingestion retry and duplicate source event |
| Owner | Operations Manager |
| State | Example only; demo check currently passes |

## Lineage validation record

Capture lineage ID, business process, source/target qualified identifiers, technical evidence, transformation, frequency, validating system owner, business owner, validation date/status, limitations and follow-up. Mark uncertain links unverified.
