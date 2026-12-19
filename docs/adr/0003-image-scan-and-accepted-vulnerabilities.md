# 0003: Scan the image, and keep one list of accepted vulnerabilities

**Status:** Accepted (16 Dec 2026).

## Context
`make audit` checks the locked dependencies, but not what ships: the image's OS packages, and the pip, setuptools and wheel the base image carries. A registry scan of a project built the same way found hundreds of findings the audit couldn't see, nearly all fixed upstream. They came from base images that lag Debian's security releases, builds that reused a stale base, and an installer left in the runtime. Nothing failed until a security team ran the scan.

Accepted vulnerabilities also lived in one place per tool: `AUDIT_ACCEPTED` in `make/backend.mk` for pip-audit, and nowhere for npm, whose audit has no per-advisory ignore.

## Decision
- **The image is built to scan clean:** the runtime stage runs `apt-get upgrade` and uninstalls pip, and `make images` builds with `--pull`.
- **`make scan` runs Trivy on the built image** and fails on a fixable high or critical vulnerability. It's pinned by tag and digest, because a tag can be re-pointed. `--ignore-unfixed` keeps the gate to what a project can act on; a vulnerability with no fix yet fails the first scan after a fix ships. CI runs it in the `images` job, after the build.
- **One list, `security/audit-accepted.txt`:** an ID at the start of each line, then the package, the fix, why, and when it goes. pip-audit gets it as `--ignore-vuln` through `AUDIT_ACCEPTED`, `scripts/npm_audit_gate.mjs` reads it for npm, and Trivy reads it as its ignorefile, since Trivy takes each line's first field and skips `#` comments.

## Consequences
- A new CVE in the base image fails the next `images` job, `main` included, with no file changed. Rebuilding with `--pull` usually clears it.
  - **Since 19 Dec 2026 the base images are pinned by digest** (OpenSSF Scorecard's Pinned-Dependencies), so a rebuild takes the same base. The fix is the weekly dependency PR that moves the digest, and CI's fresh build still runs `apt-get upgrade`. The uv image's digest moves with `UV_VERSION`.
- The list is security debt, not an allowlist: the file's header and the self-review say so, and each line names when it goes.
- Only the API image is scanned. The web image is for local development; the site ships as a static export.
