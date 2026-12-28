# Microsoft Purview — proposed operationalisation

This is a design and onboarding checklist for a real authorised environment, not an exported Purview configuration or evidence of a tenant deployment. Feature names, connector coverage, permissions and lineage availability depend on product version and integration; confirm against the relevant tenant and current official documentation before implementation.

## Metadata mapping

| Local artefact | Conceptual catalogue target |
|---|---|
| Asset ID, location, source, type | Technical asset identity and source hierarchy |
| Domain and collection/grouping | Governed segmentation of assets and access scope |
| Description, dictionary and type | Asset description and column metadata |
| Owner and steward roles | Accountable contacts / stewardship workflow |
| Glossary term and linked asset | Business vocabulary and term associations |
| Classification and CDE flags | Classification policy and custom/governance attributes where supported |
| System lineage | Supported lineage relationships or approved manual/API representation |
| Quality rules | Linked quality validation process, results and issue references |

## Proposed onboarding workflow

1. Confirm authorised inventory and permissions; designate administrators, asset owners, stewards and reviewers.
2. Register supported sources (SQL Server, data lake and report platform as appropriate); configure least-privilege scanning using approved identities, not copied secrets.
3. Use a limited-scope dry run, compare discovered assets with inventory, and investigate missing sources and duplicate names.
4. Curate glossary, names, business descriptions, steward roles, classifications and CDE designations. Resolve discrepancies before publication.
5. Inspect available system and transformation lineage; document gaps. Verify a selected reporting flow end to end with owners.
6. Review access, metadata exposure, scan schedules, failed scans, lifecycle change and deprecation; capture sign-off and ownership.
7. Track approvals and business issues in Jira/Confluence and controlled SharePoint records.

No real connection string, service principal, private endpoint or client credentials are included. Do not upload real client assets without authorisation.
