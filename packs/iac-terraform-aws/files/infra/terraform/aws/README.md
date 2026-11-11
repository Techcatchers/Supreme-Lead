# AWS infrastructure (Terraform)

A small baseline you can grow:
@@IF frontend@@
- **The site:** the static export (`web/out/`) on a private S3 bucket behind **CloudFront** (origin access control, security headers, HTTPS on the `cloudfront.net` domain);
@@ENDIF@@
@@IF backend@@
- **The API:** **App Runner** pulling from **ECR**@@IF frontend@@, served on the site's own domain at `/api/*` through CloudFront@@ENDIF_INLINE@@;
- **RDS PostgreSQL 17** in the default VPC, reached through an App Runner VPC connector;
- **Secrets Manager** holding `DATABASE_URL`;
@@ENDIF@@
- a **GitHub OIDC** role for CI.

## First apply
1. `cp terraform.tfvars.example terraform.tfvars`, then edit it.
2. Optionally, configure the S3 backend in `versions.tf`.
@@IF backend@@
3. **Push the API image before the service starts.** Either apply in two steps (first `terraform apply -target=aws_ecr_repository.api`, then `make images` and push, then a full apply), or set `image_tag` to an image that already exists.
@@ENDIF@@
@@IF frontend@@
4. **Publish the site:** `make publish-web` builds `web/out/` and syncs it to the bucket (HTML with `Cache-Control: no-cache`). The URL is the `site_url` output.
@@ENDIF@@

See `docs/guidelines/infrastructure.md`. @@IF backend@@The usual cost driver is RDS. @@ENDIF_INLINE@@Destroy non-prod environments you don't need.
