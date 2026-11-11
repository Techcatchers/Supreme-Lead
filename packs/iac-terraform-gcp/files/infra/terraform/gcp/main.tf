locals {
  name    = "${var.app_name}-${var.environment}"
  is_prod = var.environment == "prod"
@@IF backend@@

  registry = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.images.repository_id}"
@@ENDIF@@
}

resource "google_project_service" "apis" {
  for_each = toset([
    "iam.googleapis.com", "iamcredentials.googleapis.com", "sts.googleapis.com",
@@IF backend@@
    "run.googleapis.com", "artifactregistry.googleapis.com", "secretmanager.googleapis.com", "sqladmin.googleapis.com",
@@ENDIF@@
@@IF frontend@@
    "compute.googleapis.com", "storage.googleapis.com",
@@ENDIF@@
  ])
  service            = each.value
  disable_on_destroy = false
}

@@IF backend@@

resource "google_artifact_registry_repository" "images" {
  repository_id = local.name
  location      = var.region
  format        = "DOCKER"
  depends_on    = [google_project_service.apis]
}

resource "google_service_account" "runtime" {
  account_id   = "${substr(local.name, 0, 20)}-run"
  display_name = "${local.name} runtime"
}

# ---------------------------------------------------------------- database
resource "random_password" "db" {
  length  = 32
  special = false
}

resource "google_sql_database_instance" "db" {
  name                = local.name
  database_version    = "POSTGRES_17"
  region              = var.region
  deletion_protection = local.is_prod
  settings {
    tier    = var.db_tier
    edition = "ENTERPRISE"
    backup_configuration { enabled = local.is_prod }
  }
  depends_on = [google_project_service.apis]
}

resource "google_sql_database" "app" {
  name     = "app"
  instance = google_sql_database_instance.db.name
}

resource "google_sql_user" "app" {
  name     = "app"
  instance = google_sql_database_instance.db.name
  password = random_password.db.result
}

resource "google_secret_manager_secret" "database_url" {
  secret_id = "${local.name}-database-url"
  replication {
    auto {}
  }
  depends_on = [google_project_service.apis]
}

resource "google_secret_manager_secret_version" "database_url" {
  secret      = google_secret_manager_secret.database_url.id
  secret_data = "postgresql+psycopg://app:${random_password.db.result}@/app?host=/cloudsql/${google_sql_database_instance.db.connection_name}"
}

resource "google_secret_manager_secret_iam_member" "runtime_reads_database_url" {
  secret_id = google_secret_manager_secret.database_url.id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.runtime.email}"
}

resource "google_project_iam_member" "runtime_cloudsql" {
  project = var.project_id
  role    = "roles/cloudsql.client"
  member  = "serviceAccount:${google_service_account.runtime.email}"
}

# ---------------------------------------------------------------- API service
resource "google_cloud_run_v2_service" "api" {
  name                = "${local.name}-api"
  location            = var.region
  deletion_protection = local.is_prod
@@IF frontend@@
  ingress             = "INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER" # only through the site's load balancer, at /api/*
@@ENDIF@@
  template {
    service_account = google_service_account.runtime.email
    volumes {
      name = "cloudsql"
      cloud_sql_instance { instances = [google_sql_database_instance.db.connection_name] }
    }
    containers {
      image = "${local.registry}/api:${var.image_tag}"
      ports { container_port = 8000 }
      env {
        name  = "ENVIRONMENT"
        value = local.is_prod ? "production" : "development"
      }
      env {
        name  = "@@ENV_PREFIX@@LOG_FORMAT"
        value = "json"
      }
      env {
        name = "DATABASE_URL"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.database_url.secret_id
            version = "latest"
          }
        }
      }
      volume_mounts {
        name       = "cloudsql"
        mount_path = "/cloudsql"
      }
    }
  }
  depends_on = [google_secret_manager_secret_iam_member.runtime_reads_database_url]
}

# Public, like the AWS and Azure APIs: the app's own auth is the boundary.
resource "google_cloud_run_v2_service_iam_member" "api_public" {
  name     = google_cloud_run_v2_service.api.name
  location = var.region
  role     = "roles/run.invoker"
  member   = "allUsers"
}
@@ENDIF@@
@@IF frontend@@

# ---------------------------------------------------------------- web: the static export on Cloud Storage behind Cloud CDN
resource "google_storage_bucket" "web" {
  name                        = "${var.project_id}-${local.name}-web"
  location                    = var.region
  uniform_bucket_level_access = true
  force_destroy               = !local.is_prod
  website {
    main_page_suffix = "index.html" # /about/ -> about/index.html
    not_found_page   = "404.html"
  }
  depends_on = [google_project_service.apis]
}

# The site's files are public by definition; data only ever comes from the API.
resource "google_storage_bucket_iam_member" "web_public" {
  bucket = google_storage_bucket.web.name
  role   = "roles/storage.objectViewer"
  member = "allUsers"
}

resource "google_compute_backend_bucket" "web" {
  name        = "${local.name}-web"
  bucket_name = google_storage_bucket.web.name
  enable_cdn  = true
  cdn_policy {
    cache_mode  = "CACHE_ALL_STATIC" # HTML is published with Cache-Control: no-cache (make publish-web)
    default_ttl = 3600
  }
  custom_response_headers = [
    "Strict-Transport-Security: max-age=31536000; includeSubDomains",
    "X-Content-Type-Options: nosniff",
    "X-Frame-Options: DENY",
    "Referrer-Policy: strict-origin-when-cross-origin",
  ]
}
@@IF backend@@

resource "google_compute_region_network_endpoint_group" "api" {
  name                  = "${local.name}-api"
  region                = var.region
  network_endpoint_type = "SERVERLESS"
  cloud_run {
    service = google_cloud_run_v2_service.api.name
  }
}

resource "google_compute_backend_service" "api" {
  name                  = "${local.name}-api"
  load_balancing_scheme = "EXTERNAL_MANAGED"
  backend {
    group = google_compute_region_network_endpoint_group.api.id
  }
}
@@ENDIF@@

resource "google_compute_global_address" "web" {
  name       = "${local.name}-web"
  depends_on = [google_project_service.apis]
}

# Same origin: the browser calls /api/* on the site's own domain, so cookies work without CORS.
resource "google_compute_url_map" "web" {
  name            = "${local.name}-web"
  default_service = google_compute_backend_bucket.web.id
@@IF backend@@
  host_rule {
    hosts        = ["*"]
    path_matcher = "site"
  }
  path_matcher {
    name            = "site"
    default_service = google_compute_backend_bucket.web.id
    path_rule {
      paths   = ["/api", "/api/*"]
      service = google_compute_backend_service.api.id
    }
  }
@@ENDIF@@
}

resource "google_compute_managed_ssl_certificate" "web" {
  name = "${local.name}-web"
  managed {
    domains = [var.domain]
  }
}

resource "google_compute_target_https_proxy" "web" {
  name             = "${local.name}-web"
  url_map          = google_compute_url_map.web.id
  ssl_certificates = [google_compute_managed_ssl_certificate.web.id]
}

resource "google_compute_global_forwarding_rule" "https" {
  name                  = "${local.name}-https"
  load_balancing_scheme = "EXTERNAL_MANAGED"
  ip_address            = google_compute_global_address.web.id
  port_range            = "443"
  target                = google_compute_target_https_proxy.web.id
}

resource "google_compute_url_map" "http_redirect" {
  name = "${local.name}-http-redirect"
  default_url_redirect {
    https_redirect = true
    strip_query    = false
  }
}

resource "google_compute_target_http_proxy" "http_redirect" {
  name    = "${local.name}-http-redirect"
  url_map = google_compute_url_map.http_redirect.id
}

resource "google_compute_global_forwarding_rule" "http" {
  name                  = "${local.name}-http"
  load_balancing_scheme = "EXTERNAL_MANAGED"
  ip_address            = google_compute_global_address.web.id
  port_range            = "80"
  target                = google_compute_target_http_proxy.http_redirect.id
}
@@ENDIF@@

# ---------------------------------------------------------------- GitHub Actions: Workload Identity Federation (no keys)
resource "google_iam_workload_identity_pool" "github" {
  workload_identity_pool_id = "${substr(local.name, 0, 24)}-gh"
  display_name              = "GitHub Actions"
  depends_on                = [google_project_service.apis]
}

resource "google_iam_workload_identity_pool_provider" "github" {
  workload_identity_pool_id          = google_iam_workload_identity_pool.github.workload_identity_pool_id
  workload_identity_pool_provider_id = "github"
  attribute_mapping = {
    "google.subject"       = "assertion.sub"
    "attribute.repository" = "assertion.repository"
  }
  attribute_condition = "assertion.repository == \"${var.github_repo}\""
  oidc {
    issuer_uri = "https://token.actions.githubusercontent.com"
  }
}

resource "google_service_account" "ci" {
  account_id   = "${substr(local.name, 0, 21)}-ci"
  display_name = "${local.name} CI"
}

resource "google_service_account_iam_member" "ci_wif" {
  service_account_id = google_service_account.ci.name
  role               = "roles/iam.workloadIdentityUser"
  member             = "principalSet://iam.googleapis.com/${google_iam_workload_identity_pool.github.name}/attribute.repository/${var.github_repo}"
}

@@IF backend@@

resource "google_project_iam_member" "ci_roles" {
  for_each = toset(["roles/run.developer", "roles/artifactregistry.writer"])
  project  = var.project_id
  role     = each.value
  member   = "serviceAccount:${google_service_account.ci.email}"
}

# Deploy revisions that run as the runtime identity, and nothing else.
resource "google_service_account_iam_member" "ci_deploys_as_runtime" {
  service_account_id = google_service_account.runtime.name
  role               = "roles/iam.serviceAccountUser"
  member             = "serviceAccount:${google_service_account.ci.email}"
}
@@ENDIF@@
@@IF frontend@@

resource "google_storage_bucket_iam_member" "ci_publishes_web" {
  bucket = google_storage_bucket.web.name
  role   = "roles/storage.objectAdmin"
  member = "serviceAccount:${google_service_account.ci.email}"
}
@@ENDIF@@
