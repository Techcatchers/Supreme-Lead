terraform {
  required_version = ">= 1.9"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 6.75" }
@@IF backend@@

    random = { source = "hashicorp/random", version = "~> 3.9" }
@@ENDIF@@
  }

  # Remote state (recommended). Create the bucket once, then uncomment:
  # backend "s3" {
  #   bucket       = "<state-bucket>"
  #   key          = "@@PROJECT_SLUG@@/terraform.tfstate"
  #   region       = "@@REGION@@"
  #   use_lockfile = true
  # }
}

provider "aws" {
  region = var.region
  default_tags {
    tags = { project = var.app_name, environment = var.environment, managed_by = "terraform" }
  }
}
