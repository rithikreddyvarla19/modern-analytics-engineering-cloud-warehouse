terraform {
  required_version = ">= 1.5.0"

  required_providers {
    snowflake = {
      source  = "Snowflake-Labs/snowflake"
      version = "~> 0.92"
    }
  }
}

provider "snowflake" {
  account  = var.snowflake_account
  user     = var.snowflake_user
  password = var.snowflake_password
  role     = var.snowflake_role
}

resource "snowflake_database" "analytics" {
  name    = var.database_name
  comment = "Analytics engineering warehouse for CRM, ERP, finance, and marketing marts."
}

resource "snowflake_warehouse" "analytics" {
  name           = var.warehouse_name
  warehouse_size = "XSMALL"
  auto_suspend   = 60
  auto_resume    = true
  comment        = "Small warehouse for dbt development and scheduled BI refreshes."
}

resource "snowflake_schema" "raw" {
  database = snowflake_database.analytics.name
  name     = "RAW"
}

resource "snowflake_schema" "staging" {
  database = snowflake_database.analytics.name
  name     = "STAGING"
}

resource "snowflake_schema" "marts" {
  database = snowflake_database.analytics.name
  name     = "MARTS"
}

resource "snowflake_file_format" "csv_standard" {
  database                    = snowflake_database.analytics.name
  schema                      = snowflake_schema.raw.name
  name                        = "CSV_STANDARD"
  format_type                 = "CSV"
  field_delimiter             = ","
  skip_header                 = 1
  field_optionally_enclosed_by = "\""
  null_if                     = ["", "NULL", "null"]
}
