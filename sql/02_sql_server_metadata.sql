/*
  SQL Server discovery template — run read-only in an authorised database.
  Not executed against a real client or SQL Server in this portfolio.
  Result sets: assets, columns, foreign keys, descriptive extended properties.
  Permissions can limit visible metadata. Review and remove sensitive names before exporting.
*/
SELECT DB_NAME() database_name,s.name schema_name,o.name asset_name,
       o.type_desc,o.create_date,o.modify_date
FROM sys.objects o JOIN sys.schemas s ON s.schema_id=o.schema_id
WHERE o.type IN ('U','V') AND o.is_ms_shipped=0
ORDER BY s.name,o.name;

SELECT DB_NAME() database_name,s.name schema_name,o.name asset_name,c.column_id,
       c.name column_name,t.name data_type,c.max_length,c.precision,c.scale,
       c.is_nullable,c.is_identity,
       CASE WHEN EXISTS (
          SELECT 1 FROM sys.indexes i JOIN sys.index_columns ic
          ON i.object_id=ic.object_id AND i.index_id=ic.index_id
          WHERE i.object_id=c.object_id AND ic.column_id=c.column_id AND i.is_primary_key=1
       ) THEN 1 ELSE 0 END is_primary_key,
       TRY_CONVERT(nvarchar(4000),ep.value) business_description
FROM sys.objects o JOIN sys.schemas s ON s.schema_id=o.schema_id
JOIN sys.columns c ON c.object_id=o.object_id
JOIN sys.types t ON t.user_type_id=c.user_type_id
LEFT JOIN sys.extended_properties ep ON ep.class=1 AND ep.major_id=c.object_id
 AND ep.minor_id=c.column_id AND ep.name=N'MS_Description'
WHERE o.type IN ('U','V') AND o.is_ms_shipped=0
ORDER BY s.name,o.name,c.column_id;

SELECT OBJECT_SCHEMA_NAME(fkc.parent_object_id) source_schema,
       OBJECT_NAME(fkc.parent_object_id) source_table,
       COL_NAME(fkc.parent_object_id,fkc.parent_column_id) source_column,
       OBJECT_SCHEMA_NAME(fkc.referenced_object_id) target_schema,
       OBJECT_NAME(fkc.referenced_object_id) target_table,
       COL_NAME(fkc.referenced_object_id,fkc.referenced_column_id) target_column,
       fk.name relationship_name
FROM sys.foreign_key_columns fkc JOIN sys.foreign_keys fk
ON fk.object_id=fkc.constraint_object_id
ORDER BY source_schema,source_table,relationship_name,fkc.constraint_column_id;

-- Dependency hints only: dynamic SQL, ETL, APIs and reports need further corroboration.
SELECT OBJECT_SCHEMA_NAME(referencing_id) referencing_schema,
       OBJECT_NAME(referencing_id) referencing_object,
       referenced_server_name,referenced_database_name,referenced_schema_name,
       referenced_entity_name,is_ambiguous
FROM sys.sql_expression_dependencies
WHERE referencing_id IS NOT NULL
ORDER BY referencing_schema,referencing_object;
