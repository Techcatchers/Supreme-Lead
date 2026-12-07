SETUP += setup-design
.PHONY: setup-design
setup-design:  ## Impeccable, pinned: your global install if you have one, else a project copy (docs/guidelines/claude-code-setup.md)
	@if [ -f "$$HOME/.claude/skills/impeccable/SKILL.md" ]; then echo "Impeccable: using your global install"; \
	else npx --yes impeccable@4.8.0 install --yes --project --providers=claude; fi
@@IF rule-subagent-models@@
	@# every subagent names its model, never inherit or Fable (AGENTS.md's working rules)
	@for f in .claude/agents/impeccable-*.md; do [ -f "$$f" ] && perl -pi -e 's/^model: (inherit|fable)$$/model: opus/' "$$f"; done; true
@@ENDIF@@
