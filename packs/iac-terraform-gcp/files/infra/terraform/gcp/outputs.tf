output "workload_identity_provider" {
  description = "For google-github-actions/auth (workload_identity_provider)."
  value       = google_iam_workload_identity_pool_provider.github.name
}

output "ci_service_account" {
  value = google_service_account.ci.email
}
@@IF frontend@@

output "site_url" {
  value = "https://${var.domain}"
}

output "site_ip" {
  description = "Point the domain's A record here; the managed certificate activates once DNS resolves."
  value       = google_compute_global_address.web.address
}

output "web_bucket" {
  description = "make publish-web uploads web/out/ here."
  value       = google_storage_bucket.web.name
}
@@ENDIF@@
@@IF backend@@

output "registry" {
  value = local.registry
}

output "api_url" {
  value = google_cloud_run_v2_service.api.uri
}
@@ENDIF@@
