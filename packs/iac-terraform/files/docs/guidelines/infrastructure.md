# Infrastructure guidelines (Terraform, @@CLOUD@@)

All infrastructure lives in `infra/terraform/@@CLOUD@@/`. **No click-ops:** a console change gets rewritten in code, or reverted.

## Rules
- **Pin everything:**
  - Terraform `>= 1.9`;
  - providers pinned with `~>`;
  - **`.terraform.lock.hcl` committed**;
  - provider upgrades in a dedicated PR.
- **State:**
  - a remote backend with locking (the block is pre-written in `versions.tf`);
  - one state per environment;
  - the state is encrypted and access to it restricted, **because it contains secrets**;
  - never commit `*.tfstate` or real `*.tfvars` (only `terraform.tfvars.example`).
- **CI identity:** GitHub Actions authenticates with **OIDC**, so there are no long-lived keys. The roles are created here, scoped to the repo, with least privilege.
- **Secrets** live in the cloud's secret manager and are referenced by the runtime, never written into code or tfvars.
- **Production safety:** deletion protection is on, and final snapshots are kept. Non-prod can be torn down freely.
- **Tags and labels** on every resource: `project`, `environment`, `managed_by=terraform`.

## Workflow
1. Edit the `.tf` files.
2. Run `make tf-fmt && make tf-validate`. It works offline, with no credentials needed.
3. **Open a PR.** CI runs fmt, init and validate, and the plan is reviewed by a person.
4. **Apply** only through an approved pipeline, or locally with the user's explicit OK. `terraform apply`, `destroy`, `import` and `state` always ask in Claude Code.
5. **Deploy order** for a new environment:
   1. apply the registries and IAM;
   2. push the images: `make images && make scan`, then push the tag `make images` gave it (`git describe`, so it names the commit) and set `image_tag` to it;
   3. apply the runtime services;
   4. publish the site (`make publish-web`), if there is one.

## The site is static
The Next.js app is a static export (`web/out/`). It's served from object storage behind the cloud's CDN: S3 + CloudFront, Cloud Storage + Cloud CDN, or Storage + Front Door. **There is no web server to run, patch or scale.**
- **One origin.** The CDN routes `/api/*` to the API, so the browser stays same-origin and cookies work without CORS.
- **The API is public** at the network level. The app's own auth is the boundary.
- **Caching.** HTML is published with `Cache-Control: no-cache`, while the hashed `_next/static/*` files are cached. API responses are never cached.
- **Security headers** are set on the CDN, because `next.config.ts` headers don't apply to an export.

## Not included yet (add when needed)
- a dedicated VPC or network;
- custom domains on AWS and Azure (GCP needs one: `domain`);
- a CSP header (it needs the export's inline-script hashes);
- autoscaling policies;
- a WAF;
- budgets and alerts;
- policy-as-code (Checkov or Trivy) and cost checks (Infracost).
