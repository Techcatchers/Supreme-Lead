# Azure infrastructure (Terraform)

A small baseline you can grow:
- a resource group;
@@IF frontend@@
- **The site:** the static export (`web/out/`) on a **Storage static website** behind **Front Door Standard** (HTTPS on the `azurefd.net` domain, HTTP→HTTPS redirect, security headers);
@@ENDIF@@
@@IF backend@@
- **The API:** **Container Apps**, with their environment and Log Analytics, pulling from **Container Registry** with a managed identity@@IF frontend@@, and served on the site's domain at `/api/*` through Front Door@@ENDIF_INLINE@@;
- **PostgreSQL Flexible Server 17**;
@@ENDIF@@
- a **federated identity** for GitHub Actions.

## First apply
1. `cp terraform.tfvars.example terraform.tfvars`, then set `subscription_id`.
2. Optionally, configure the azurerm backend in `versions.tf`.
@@IF backend@@
3. **Push the API image before the app starts:** apply the registry first (`-target=azurerm_container_registry.main`), push the image, then run a full apply.
@@ENDIF@@
@@IF frontend@@
4. **Publish the site:** `make publish-web` builds `web/out/` and syncs it to the `$web` container (HTML with `Cache-Control: no-cache`). The URL is the `site_url` output.

Front Door Standard has a fixed monthly base fee; it's the main cost of a site-only environment.
@@ENDIF@@

See `docs/guidelines/infrastructure.md`.
