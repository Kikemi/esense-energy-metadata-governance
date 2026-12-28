# Data quality and metadata change procedure

## Quality rule design

Rules must relate to a business risk, asset/CDE, measurable condition, threshold and responsible steward. The included rules focus on uniqueness, completeness, validity, referential integrity, internal consistency and reporting reconciliation. They demonstrate correctness against the synthetic dataset only: passing checks are not independent confirmation of real-world accuracy or quality.

## Exception lifecycle

1. Capture rule ID, run time, asset, exception count and controlled evidence (no unnecessary personal data).
2. Assess business impact and priority; steward assigns an owner/custodian.
3. Investigate at source and across documented lineage; differentiate source error, mapping logic, timing and definition conflict.
4. Agree correction or formally accepted exception; avoid uncontrolled modification of authoritative data.
5. Re-run the check and compare evidence; owner approves closure.
6. Record prevention action and monitor recurrence.

## Change workflow

A proposed schema, business definition, ownership, classification or pipeline change must be recorded, assessed for upstream/downstream impact, approved by the relevant owner, versioned, implemented with custodian review, tested and communicated. For deprecation, identify consumers and agree a migration date; retain the catalogue record with an appropriate lifecycle state.

## Suggested measures (not actual client results)

| Measure | Definition |
|---|---|
| Catalogue coverage | Confirmed catalogued assets / validated in-scope inventory |
| Definition completeness | Fields with owner-approved definitions / in-scope fields |
| Ownership completeness | Assets with accepted owner assignment / catalogued assets |
| Lineage coverage | Required pathways validated with evidence / required pathways |
| Quality exception rate | Exceptions / eligible records for a defined rule |
| Issue resolution timeliness | Closed issues within agreed target / closed issues |

Set baselines and targets with owners; publish numerator, denominator, date, scope and exceptions. Avoid extrapolating demo counts to client outcomes.
