SETUP += setup-web
LINT += lint-web
FMT += fmt-web
TYPECHECK += typecheck-web
TEST += test-web
AUDIT += audit-web

.PHONY: setup-web lint-web fmt-web typecheck-web test-web build-web e2e audit-web
setup-web:
	cd web && npm install
lint-web:
	cd web && npm run lint && npm run format:check
fmt-web:
	cd web && npm run format && npm run lint:fix
typecheck-web:
	cd web && npm run typecheck
test-web:
	cd web && npm run test
build-web:
	cd web && npm run build
audit-web:  ## npm audit on the production packages: high and critical fail, unless security/audit-accepted.txt lists them
	cd web && npm audit --omit=dev --json | node ../scripts/npm_audit_gate.mjs ../security/audit-accepted.txt
e2e:  ## Playwright + axe (installs Chromium on first run)
	cd web && npx playwright install chromium && npm run e2e
