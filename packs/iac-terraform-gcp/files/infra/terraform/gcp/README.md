# Google Cloud infrastructure (Terraform)

A small baseline you can grow:
@@IF frontend@@
- **The site:** the static export (`web/out/`) on a **Cloud Storage** bucket served by **Cloud CDN** through an external HTTPS load balancer (managed certificate, HTTP→HTTPS redirect, security headers);
@@ENDIF@@
@@IF backend@@
- **The API:** **Cloud Run**, pulling from **Artifact Registry**. It's public (`allUsers` invoker; the app's own auth is the boundary)@@IF frontend@@ and reachable only through the load balancer, on the site's domain at `/api/*`@@ENDIF_INLINE@@;
- **Cloud SQL PostgreSQL 17**, reached through the Cloud SQL volume;
- **Secret Manager** holding `DATABASE_URL`;
@@ENDIF@@
- **Workload Identity Federation** for GitHub Actions.

## First apply
1. `cp terraform.tfvars.example terraform.tfvars`, then set `project_id`@@IF frontend@@ and `domain`@@ENDIF_INLINE@@.
2. Optionally, configure the GCS backend in `versions.tf`.
@@IF backend@@
3. **Push the API image before the service starts:** apply the registry first (`-target=google_artifact_registry_repository.images`), push the image (`make images`, then tag and push to the `registry` output), then run a full apply.
@@ENDIF@@
@@IF frontend@@
4. **DNS:** point the domain's A record at the `site_ip` output. The managed certificate turns active once DNS resolves (usually 15–60 minutes).
5. **Publish the site:** `make publish-web` builds `web/out/` and syncs it to the bucket (HTML with `Cache-Control: no-cache`).

**Org policy:** public access needs `allUsers` grants (the bucket@@IF backend@@ and the API@@ENDIF_INLINE@@). If your organisation enforces domain-restricted sharing (`iam.allowedPolicyMemberDomains`), ask for an exception for this project first.
@@ENDIF@@

See `docs/guidelines/infrastructure.md`.
