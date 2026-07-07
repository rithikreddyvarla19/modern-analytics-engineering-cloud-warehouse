output "database_name" {
  value = snowflake_database.analytics.name
}

output "warehouse_name" {
  value = snowflake_warehouse.analytics.name
}

output "schemas" {
  value = [
    snowflake_schema.raw.name,
    snowflake_schema.staging.name,
    snowflake_schema.marts.name
  ]
}
