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
.PHONY: up down logs tidy-docker@@IF backend@@ images scan@@ENDIF_INLINE@@
up: $(LOCKFILES)  ## local stack (docker compose)
	docker compose up -d --build --remove-orphans  # orphans (services since removed) block network changes
down:
	docker compose down
logs:
	docker compose logs -f --tail=200
@@IF backend@@
# UV_SEED=<dir>: a uv cache for the build to start from (CI passes its own; uv-seed in docker/api.Dockerfile).
# --pull fetches the base images afresh. They're pinned by digest, which the weekly dependency PRs move. The image is tagged
# latest, and from a clean tree with `git describe` too (push that one: it names the commit), so no
# pushable tag holds uncommitted changes. It's labelled with the commit.
images: uv.lock  ## build the production image (the web is a static export: make build-web)
	rev=$$(git describe --always 2>/dev/null); \
	if [ -n "$$(git status --porcelain 2>/dev/null)" ]; then rev=; echo "Uncommitted changes: tagged latest only. Commit for a tag you can push."; fi; \
	docker build --pull $(if $(UV_SEED),--build-context uv-seed=$(UV_SEED),) \
	  --label org.opencontainers.image.revision="$$(git rev-parse HEAD 2>/dev/null)" \
	  -f docker/api.Dockerfile -t @@PROJECT_SLUG@@-api $${rev:+-t "@@PROJECT_SLUG@@-api:$$rev"} .
# Trivy, pinned by digest (a tag can be re-pointed), on the image `make images` built: its OS and
# Python packages. A fixable high or critical vulnerability fails unless security/audit-accepted.txt
# lists it (Trivy reads each line's first field); one with no fix yet fails the first scan after a
# fix ships. The vulnerability database is cached in the trivy-cache volume.
TRIVY := aquasec/trivy:0.77.0@sha256:6c905f47039ccead7e05e9c452b9a880e02d5a410d7eb6b70fa71fd9f7f54a36
scan:  ## the production image against known vulnerabilities (make images first)
	docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v trivy-cache:/root/.cache/trivy \
	  -v "$(CURDIR)/security/audit-accepted.txt:/audit-accepted.txt:ro" $(TRIVY) image --no-progress --table-mode detailed \
	  --severity HIGH,CRITICAL --ignore-unfixed --ignorefile /audit-accepted.txt --exit-code 1 @@PROJECT_SLUG@@-api
@@ENDIF@@
# This project's leftovers only. Named volumes stay, the database's included: never `docker volume
# prune` or `docker system prune --volumes`, which delete a stopped stack's data.
tidy-docker:
	-docker compose rm -f -v   # stopped containers and their anonymous volumes
	-docker image prune -f --filter label=com.docker.compose.project=@@PROJECT_SLUG@@   # untagged images of this project
	-docker builder prune -f --filter until=168h   # build cache older than a week (cache only)
@@IF backend@@
	-docker images @@PROJECT_SLUG@@-api --format '{{.Repository}}:{{.Tag}}' | grep -v ':latest$$' | xargs -r docker rmi   # commit tags; latest stays
@@ENDIF@@
