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
  description = "owner/repo allowed to assume the CI role through GitHub OIDC."
  type        = string
  default     = "@@GITHUB_REPO@@"
}

variable "github_oidc_provider_arn" {
  description = "Existing GitHub OIDC provider ARN (one per account). Leave empty to create it."
  type        = string
  default     = ""
}
@@IF backend@@

variable "image_tag" {
  type    = string
  default = "latest"
}

variable "db_instance_class" {
  type    = string
  default = "db.t4g.micro"
}
@@ENDIF@@
