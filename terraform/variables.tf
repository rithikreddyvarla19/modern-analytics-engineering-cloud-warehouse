variable "snowflake_account" {
  type        = string
  description = "Snowflake account identifier."
}

variable "snowflake_user" {
  type        = string
  description = "Snowflake user for Terraform."
}

variable "snowflake_password" {
  type        = string
  description = "Snowflake password. Use environment variables or a secure tfvars workflow."
  sensitive   = true
}

variable "snowflake_role" {
  type        = string
  description = "Snowflake role used to create demo objects."
  default     = "ACCOUNTADMIN"
}

variable "database_name" {
  type        = string
  description = "Analytics database name."
  default     = "ANALYTICS_WAREHOUSE"
}

variable "warehouse_name" {
  type        = string
  description = "Warehouse name."
  default     = "ANALYTICS_WH"
}
