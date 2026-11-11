output "ci_role_arn" {
  description = "Role for GitHub Actions (aws-actions/configure-aws-credentials with role-to-assume)."
  value       = aws_iam_role.ci.arn
}
@@IF frontend@@

output "site_url" {
  value = "https://${aws_cloudfront_distribution.web.domain_name}"
}

output "web_bucket" {
  description = "make publish-web uploads web/out/ here."
  value       = aws_s3_bucket.web.bucket
}
@@ENDIF@@
@@IF backend@@

output "api_url" {
  value = "https://${aws_apprunner_service.api.service_url}"
}

output "api_repository_url" {
  value = aws_ecr_repository.api.repository_url
}

output "database_url_secret_arn" {
  value = aws_secretsmanager_secret.database_url.arn
}
@@ENDIF@@
