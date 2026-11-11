variable "subscription_id" {
  type    = string
  default = "@@CLOUD_ACCOUNT@@"
}

variable "location" {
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
  description = "owner/repo whose main branch may deploy through the federated identity."
  type        = string
  default     = "@@GITHUB_REPO@@"
}

@@IF backend@@
variable "image_tag" {
  type    = string
  default = "latest"
}
@@ENDIF@@
