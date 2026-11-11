output "ci_client_id" {
  description = "For azure/login (client-id) together with tenant-id and subscription-id."
  value       = azurerm_user_assigned_identity.ci.client_id
}
@@IF frontend@@

output "site_url" {
  value = "https://${azurerm_cdn_frontdoor_endpoint.web.host_name}"
}

output "web_storage_account" {
  description = "make publish-web uploads web/out/ to its $web container."
  value       = azurerm_storage_account.web.name
}
@@ENDIF@@
@@IF backend@@

output "registry_login_server" {
  value = azurerm_container_registry.main.login_server
}

output "api_url" {
  value = "https://${azurerm_container_app.api.ingress[0].fqdn}"
}
@@ENDIF@@
