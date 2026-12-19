# Security

## Reporting a vulnerability

Please report it privately, through GitHub: https://github.com/Techcatchers/Supreme-Lead/security/advisories/new (the repo's **Security** tab, then **Report a vulnerability**). Don't open a public issue or PR for it.

Say what's affected, how to reproduce it, and what it lets someone do. You'll get an answer as soon as a maintainer can. The vulnerability is disclosed once a fix is released, in a GitHub security advisory, on a date agreed with you, and the fix is credited to you unless you'd rather it weren't.

## What's in scope

- `init_project.py` and the scripts beside it.
- What it writes into a new project: the defaults, hooks, CI, Dockerfiles, Terraform, the Claude Code permissions, and the agent core (the model facade, the runtime and its fact-check).

A vulnerability in a package a project installs belongs to that package's maintainers. Tell us too when a version the template pins needs a bump: a new project's `make audit` fails on any known vulnerability, so it's a bug here as well.

## Supported versions

The latest release on `main`. A project made from an older one keeps working; to take a fix, apply its change to the project, or render a new project and compare.
