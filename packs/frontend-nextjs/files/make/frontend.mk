SETUP += setup-web
LINT += lint-web
FMT += fmt-web
TYPECHECK += typecheck-web
TEST += test-web

.PHONY: setup-web lint-web fmt-web typecheck-web test-web build-web e2e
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
e2e:  ## Playwright + axe (installs Chromium on first run)
	cd web && npx playwright install chromium && npm run e2e
