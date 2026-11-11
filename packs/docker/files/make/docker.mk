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

.PHONY: up down logs@@IF backend@@ images@@ENDIF_INLINE@@
up: $(LOCKFILES)  ## local stack (docker compose)
	docker compose up -d --build
down:
	docker compose down
logs:
	docker compose logs -f --tail=200
@@IF backend@@
images: uv.lock  ## build the production image (the web is a static export: make build-web)
	docker compose build api
@@ENDIF@@
