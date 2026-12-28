# Metadata standard and classification

## Minimum metadata model

| Level | Required attributes | Control |
|---|---|---|
| Catalogue | Asset ID, name, type, domain, source/location, business description, owner, steward, classification, criticality, refresh, status | Unique stable identifier; required fields |
| Dictionary | Asset/field, type, nullable, key, references, definition, classification, CDE flag, owner/steward, validation, status | Reconcile to authoritative schema |
| Glossary | Term, plain-language definition, domain, owner, mapped asset, review status/date (production) | Resolve duplicates; owner approval |
| Lineage | ID, source, target, payload, rule, evidence status; production adds validation date and evidence reference | Distinguish observed from proposed |
| Quality | Rule ID, asset, dimension, logic, threshold, steward, result and run context | Record exceptions; never silently suppress |
| Production change log | Request ID, requester, old/new value, rationale, reviewer, approval, effective date | Version and auditable sign-off |

## Naming and glossary

Use singular snake_case for demo physical tables and fields; meaningful business-friendly glossary terms; stable identifiers independent of display names. Use explicit units (kWh, minutes, CAD) and specify time period, population and inclusion/exclusion rules. Distinguish missing descriptions from approved terms. No glossary term should imply accuracy or compliance without supporting evidence.

## Proposed classification taxonomy

| Label | Meaning | Example | Proposed handling |
|---|---|---|---|
| Public | Approved for unrestricted sharing | Public approved energy tariff description | Publish only after review |
| Internal | Business information not intended for unrestricted release | Service zone | Authenticated, need-to-know |
| Confidential | Commercial or potentially identifiable data | Customer reference, net billing amount | Role-based access, controlled exports |
| Restricted | High sensitivity; tightly controlled | Workforce reference and employee linkage | Minimum access, controlled storage, approvals |

Classification is proposed from semantic types, not a determination of actual personal data; all demonstration records are fictional. The asset classification uses the most restrictive field. Real retention/security requirements must be confirmed by authorised privacy/security stakeholders and applicable law. A catalogue should expose only metadata that viewers are authorised to see.

## Critical data elements

Assess business impact of error, decision/report dependence, operational continuity, financial significance, protection needs, ownership and quality monitoring. Prioritise fields with material impact, review with domain owners, record rationale and link quality rules. In the demo, CDE flags are proposed; a real approval register would track decision, reviewer, rationale and review dates.
