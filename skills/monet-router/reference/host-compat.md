# Host compatibility

Use the current host's native tools and permission model. This file translates host mechanics only. The selected skill's workflow, safety rules, approvals, and stopping conditions still control.

## Claude Code

Follow the selected skill literally. Claude Code expands its plugin variables, exposes its named tools, and supplies typed slash-command arguments as `$ARGUMENTS`.

## Codex

- Treat the user's request that invoked the skill as `$ARGUMENTS`.
- Resolve `${CLAUDE_SKILL_DIR}` to the directory containing the selected `SKILL.md` and `${CLAUDE_PLUGIN_ROOT}` to the installed Monet plugin root. Codex also exposes `PLUGIN_ROOT` to plugin hooks.
- Translate named Claude tools to the current host's equivalent capability. A named tool never grants permission or proves that a capability is installed.
- To invoke a sibling skill, read that sibling's `SKILL.md` completely and follow it. Do not search for a literal Claude `Skill` tool.
- Resolve `${user_config.branch_prefix}` and `${user_config.data_dir}` by running `python3 <plugin-root>/tools/monet_config.py`. Use the returned values before applying the existing fallback in a skill.
- For `gang`, `source`, and `web-operator`, read `reference/codex.md` in that skill before following its workflow.
- `source` and `think` are explicit-only skills in Codex. Run them only when the user invokes or clearly names them.

If a required host capability is unavailable, report the missing capability and stop at the same boundary the selected skill specifies. Never invent a tool name or silently substitute an external service.
