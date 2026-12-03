# Codex execution notes

These notes replace Claude-specific mechanics only. The charter, evaluator independence, owner rulings, delivery rules, and source engine remain authoritative.

- Keep `monet-source`, the run directory, leases, rounds, and event files as the source of truth.
- The main Codex agent is the Brain. Use a collaboration agent for the developer and fresh collaboration agents for evaluator rounds.
- Wait for agent completion notifications or mailbox updates. Do not poll transcripts or reuse an evaluator for a later round.
- Do not require Claude background sessions, Monitor, ScheduleWakeup, model aliases, or the `claude` CLI. Translate those operations to Codex collaboration and wait tools.
- Create a Codex Goal only when the user explicitly asks the run to persist to completion. The source engine remains the run-state authority.
- For compaction recovery, write `<repo>/.codex/handoff-relay.json` with a repository-contained `procedure` path. The bundled hook reads it only after compaction and only after the user trusts the hook.
- Keep all owner confirmation and remote-write boundaries from the source skill.
