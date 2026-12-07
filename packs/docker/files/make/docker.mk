LOCKFILES :=
@@IF backend@@
LOCKFILES += uv.lock
uv.lock: pyproject.toml
	uv lock
@@ENDIF@@
@@IF frontend@@
LOCKFILES += web/package-lock.json
web/package-lock.json: web/package.json
	cd web && npm install --package-lock-only --no-audit --no-fund
@@ENDIF@@

TIDY += tidy-docker
.PHONY: up down logs tidy-docker@@IF backend@@ images@@ENDIF_INLINE@@
up: $(LOCKFILES)  ## local stack (docker compose)
	docker compose up -d --build --remove-orphans  # orphans (services since removed) block network changes
down:
	docker compose down
logs:
	docker compose logs -f --tail=200
@@IF backend@@
# UV_SEED=<dir>: a uv cache for the build to start from (CI passes its own; uv-seed in docker/api.Dockerfile).
images: uv.lock  ## build the production image (the web is a static export: make build-web)
	docker build $(if $(UV_SEED),--build-context uv-seed=$(UV_SEED),) -f docker/api.Dockerfile -t @@PROJECT_SLUG@@-api .
@@ENDIF@@
# This project's leftovers only. Named volumes stay, the database's included: never `docker volume
# prune` or `docker system prune --volumes`, which delete a stopped stack's data.
tidy-docker:
	-docker compose rm -f -v   # stopped containers and their anonymous volumes
	-docker image prune -f --filter label=com.docker.compose.project=@@PROJECT_SLUG@@   # untagged images of this project
	-docker builder prune -f --filter until=168h   # build cache older than a week (cache only)
