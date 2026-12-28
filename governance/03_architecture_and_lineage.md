# Architecture and lineage

**Illustrative, reconstructed system view.** This diagram is not a verified client architecture. The local SQLite database simulates conformed entities and views; external sources, cloud lake, SQL Server, Power BI and Purview are not connected.

```mermaid
flowchart LR
  CRM[CRM: customer and contract] --> L[Cloud data lake]
  API[Metering API] --> L
  OPS[Operations platform] --> L
  ERP[ERP: product sales supplier] --> L
  HR[HR system] --> L
  XL[Controlled Excel files] --> L
  L --> W[SQL Server warehouse]
  W --> BI[Power BI reports]
  W -. metadata .-> P[Microsoft Purview]
  BI -. metadata .-> P
  P -. governance review .-> G[SharePoint / Jira / Confluence]
```

## Business lineage: consumption

```mermaid
flowchart LR
    A[Meter readings] --> B[Check meter and site keys]
    B --> C[Preserve estimated flag]
    C --> D[Aggregate by month and service zone]
    D --> E[Monthly consumption metric in kWh]
    E --> F[Operations review]
```

## Business lineage: posted sales

```mermaid
flowchart LR
    A[ERP billing records] --> B[Filter Posted transactions]
    X[CRM contracts] --> C[Join contract and product]
    Y[ERP product reference] --> C
    B --> C
    C --> D[Group by posting month and product]
    D --> E[Net posted CAD amount]
    E --> F[Finance review]
```

## Local relational implementation

```mermaid
erDiagram
    CUSTOMER ||--o{ SERVICE_SITE : has
    SERVICE_SITE ||--o{ METER : contains
    METER ||--o{ METER_READING : emits
    SERVICE_SITE ||--o{ OUTAGE_EVENT : experiences
    CUSTOMER ||--o{ CONTRACT : signs
    PRODUCT ||--o{ CONTRACT : covers
    CONTRACT ||--o{ SALES_TRANSACTION : bills
    SUPPLIER ||--o{ PURCHASE_ORDER : receives
    EMPLOYEE ||--o{ PURCHASE_ORDER : requests
    PURCHASE_ORDER ||--o{ PURCHASE_ORDER_LINE : contains
```

## Evidence levels and lineage validation

- **Conceptual:** architectural pathways proposed in system_lineage.csv; validate extraction jobs, connectors, source owners, access rights and schedules.
- **Implemented locally:** the SQL view definitions, test results and report-source mapping establish reproducible synthetic transformations.
- **Not established:** production lineage completeness, connector support for a specific tenant, ETL job coverage, source-level reconciliation against the client.

For each link capture stable asset IDs, source/target, business purpose, transformation logic, transport, evidence link, responsible role, last validation and gaps. Cross-check job definitions, SQL dependencies, API contracts, pipeline logs and report models. Manual relationships require owner sign-off. A foreign key is a relationship, not evidence of a data pipeline. Never infer movement solely from similar names.
