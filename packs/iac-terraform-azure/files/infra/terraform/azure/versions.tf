terraform {
  required_version = ">= 1.9"
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "~> 5.13" }
@@IF backend@@

    random = { source = "hashicorp/random", version = "~> 3.9" }
@@ENDIF@@
  }

  # Remote state (recommended). Create the storage account once, then uncomment:
  # backend "azurerm" {
  #   resource_group_name  = "<state-rg>"
  #   storage_account_name = "<statestorage>"
  #   container_name       = "tfstate"
  #   key                  = "@@PROJECT_SLUG@@.tfstate"
  # }
}

provider "azurerm" {
  features {}
  subscription_id = var.subscription_id
}
