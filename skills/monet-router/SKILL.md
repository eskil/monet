---
name: monet-router
description: Use when the user asks to use Monet, asks what Monet can do, or describes a Monet workflow without naming a more specific Monet skill. Routes the request to the smallest matching Monet skill while preserving that skill's safety and approval rules.
---

# Monet router

Route the request to one sibling skill. Read that skill's `SKILL.md` completely before acting, then follow it as the controlling workflow. Do not combine skills unless the selected workflow explicitly calls another one.

Read `reference/host-compat.md` first and apply the section for the current host.

## Route

| Request | Skill |
|---|---|
| Review uncommitted or branch changes | `review-local` |
| Review a GitHub pull request | `pr` |
| Review a Go repository against conventions | `review-code` |
| Commit, push, or open a pull request | `ship` |
| Draft only a commit message | `git-draft-commit` |
| Draft only a pull request | `git-draft-pr` |
| Summarize changed files and commits | `git-changes` |
| Explain completed work | `teach` |
| Make prose sound like the user | `voice` |
| Extract a writing persona | `distill-voice` |
| Visualize findings in HTML | `paint` |
| Make a visual design by rounds of choices | `visual-design` |
| Create a Hairline figure | `hairline-create` |
| Operate an authenticated browser | `web-operator` |
| Turn specs into reviewed pull requests with a fleet | `gang` |
| Run a long research, design, or report job | `source` |
| Make a task more ambitious | `think` |
| Continue work in a fresh session | `handoff` |
| Show work in flight and estimates | `inflight` |
| Refresh a work stream roadmap | `roadmap` |
| Inspect Monet's wiring and capabilities | `status` |
| List Monet commands | `help` |
| Create a new Monet skill | `new-skill` |
| Identify the current workspace type | `cwd-context` |

When two routes seem plausible, choose the narrower workflow. If the user's requested action is still materially ambiguous, ask one concise question.
