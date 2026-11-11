variable "project_id" {
  type    = string
  default = "@@CLOUD_ACCOUNT@@"
}

variable "region" {
  type    = string
  default = "@@REGION@@"
}

variable "app_name" {
  type    = string
  default = "@@PROJECT_SLUG@@"
}

variable "environment" {
  type    = string
  default = "dev"
  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "environment must be dev, staging or prod."
  }
}

variable "github_repo" {
  description = "owner/repo allowed to impersonate the CI service account through Workload Identity Federation."
  type        = string
  default     = "@@GITHUB_REPO@@"
}
@@IF frontend@@

variable "domain" {
  description = "The site's hostname, e.g. app.example.com. Google-managed HTTPS needs a domain you control."
  type        = string
}
@@ENDIF@@
@@IF backend@@

variable "image_tag" {
  type    = string
  default = "latest"
}

variable "db_tier" {
  type    = string
  default = "db-f1-micro"
}
@@ENDIF@@
