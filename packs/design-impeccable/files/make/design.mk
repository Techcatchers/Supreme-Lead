SETUP += setup-design
.PHONY: setup-design
setup-design:  ## Impeccable, pinned: your global install if you have one, else a project copy (docs/guidelines/claude-code-setup.md)
	@if [ -f "$$HOME/.claude/skills/impeccable/SKILL.md" ]; then echo "Impeccable: using your global install"; \
	else npx --yes impeccable@4.8.0 install --yes --project --providers=claude; fi
