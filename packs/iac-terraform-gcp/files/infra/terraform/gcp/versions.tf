terraform {
  required_version = ">= 1.9"
  required_providers {
    google = { source = "hashicorp/google", version = "~> 8.10" }
@@IF backend@@

    random = { source = "hashicorp/random", version = "~> 3.9" }
@@ENDIF@@
  }

  # Remote state (recommended). Create the bucket once, then uncomment:
  # backend "gcs" {
  #   bucket = "<state-bucket>"
  #   prefix = "@@PROJECT_SLUG@@"
  # }
}

provider "google" {
  project        = var.project_id
  region         = var.region
  default_labels = { project = var.app_name, environment = var.environment, managed_by = "terraform" }
}
