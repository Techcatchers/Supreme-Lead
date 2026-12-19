## What this changes

<!-- One or two sentences: what a new project gets now that it didn't before, or what's fixed. -->

## How it was checked

- [ ] `python3 init_project.py --selftest` passes
- [ ] A project the change touches was rendered, and `make setup`, `make check` and `make audit` pass in it (flags: `...`)
- [ ] An agent change: its eval was recorded on a model anyone can run, and the recordings are committed
- [ ] `uvx ruff@0.17.4 format .` and `uvx ruff@0.17.4 check .` are clean

## Docs

- [ ] A `CHANGELOG.md` entry under Unreleased
- [ ] An ADR in `docs/adr/`, if the decision spans packs
- [ ] No names, IDs or data from an employer, a client or a real project (CONTRIBUTING.md, "What never goes in")
