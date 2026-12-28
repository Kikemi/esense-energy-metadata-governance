# Reconstructed project charter and acceptance criteria

| Item | Definition |
|---|---|
| Sponsor | Proposed executive sponsor (role to confirm); no named client |
| Delivery lead | Data Governance Consultant, eSense Solutions |
| Business objective | Establish a discoverable, consistent and accountable metadata foundation |
| In scope | Six domains; business/technical definitions, catalogue, business and system lineage; reporting mappings; stewardship and quality controls |
| Out of scope | Real tenant deployment, remediation of client pipelines, sharing client records, formal compliance certification, financial outcome guarantees |
| Constraints | Limited SME resources; system-owner engagement; source permissions; confidentiality; review before publication |
| Assumptions | Illustrative architecture, role names and refresh expectations are proposed; no client baseline is available |

## Deliverables and proposed acceptance

| Deliverable | Acceptance criterion (proposal, not historic result) | Approver role |
|---|---|---|
| Inventory | Every in-scope identified asset has unique ID, domain, system, definition and accountable role or recorded gap | Domain data owner |
| Dictionary | Extracted fields reconciled to schema; definition, type, key, classification and steward captured | Data steward and technical custodian |
| Glossary / CDEs | Definitions have owner, decision rationale and links to assets; CDE list is reviewed | Governance council / owner |
| Lineage | Upstream/downstream systems are named; business process, transformation and gaps are documented | System owner + business owner |
| Catalogue | Search and navigation tested; metadata access matches role | Catalogue administrator |
| Quality | Agreed checks have exception threshold and owner; failing rules assigned for investigation | Data owner |
| Handover | Documentation, training and maintenance cadence agreed | Sponsor |

## Proposed stage gates

Discovery → metadata validation → ownership and glossary review → lineage validation → catalogue onboarding → quality and handover. Gates can overlap; approval evidence should be logged rather than inferred.
