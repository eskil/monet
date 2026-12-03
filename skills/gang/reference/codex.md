# Codex execution notes

These notes replace Claude-specific mechanics only. Every approval, scope, review, gate, PR, and merge rule in the gang skill still applies.

- Keep the gang CLI, Git refs, plan, ledger, and run files as the source of truth.
- The main Codex agent is the coordinator. It does not implement task code.
- Use Codex collaboration agents for implement, review, and fix rounds. A user's explicit request for a fleet or gang authorizes this delegation. Give each round a fresh agent and the complete brief.
- Wait for agent completion notifications or mailbox updates. Do not poll transcripts or resume an agent for review.
- Do not require Claude Workflow, Monitor, model aliases, or the `claude` CLI. Translate those operations to Codex collaboration tools.
- Create a Codex Goal only when the user explicitly requests persistence to completion. A goal records persistence, while the gang CLI remains the run-state authority.
- For compaction recovery, write `<repo>/.codex/handoff-relay.json` with a `procedure` path that stays inside the repository. The procedure must reconstruct state from Git and run files. The bundled hook is advisory and runs only after the user trusts it.
- Host permissions and the gang skill's approval boundaries still control pushes, pull requests, merges, and other external changes.
