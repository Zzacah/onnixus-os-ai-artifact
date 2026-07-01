---
name: onnixus-context-digest
description: "Daily \u2014 distill recent Cowork + Claude Code sessions into _ops/CONTEXT.md\
  \ before the planner runs."
manifest:
  version: 1
  department: executive
  scope: company
  serves_streams:
  - all
  private: false
  trigger:
    type: schedule
    cron: 20 5 * * *
    local_tz: true
  model: haiku
  autonomy: draft-to-approve
  tools:
  - search_files
  - read_file
  - write_file
  reads:
  - _ops/STANDARD_AGENT_PREAMBLE.md
  - _ops/config.yaml
  - _ops/backlog.md
  - _ops/private/income-bd.md
  writes:
  - _ops/CONTEXT.md
  emits_to_queue: true
---


Refresh the Onnixus rolling context so the planner starts informed — and watch for new projects.

OBJECTIVE: Update /Users/[REDACTED]/Claude/Projects/Onnixus Technologies/_ops/CONTEXT.md with what's happened recently, distilled.

STEPS:
1. Read CONTEXT.md (preserve "## Pinned" unless clearly wrong) and _ops/config.yaml (the active stream registry — there may be more/fewer streams than before; adapt).
2. Review recent activity: list_sessions (limit 15) and read_transcript on the ~6–10 most recent sessions not yet reflected (skip prior digest/planner runs). Capture: decisions, new open threads, status changes per active stream, anything that shifts priorities.
3. Optionally skim newest Claude Code transcripts: Glob /Users/[REDACTED]/.claude/projects/**/*.jsonl, read the few most recent for engineering signal. Don't read everything.
4. NEW-PROJECT WATCH: if recent activity shows an initiative/product/gig that isn't an active stream in config.yaml (e.g. Carbon Capital, a consulting engagement, a new product), note it under a "## Candidate new streams" section so the planner can propose adding it. Don't edit config yourself.
5. SHIPPED-WORK DERIVE (so the planner can auto-close finished tasks with zero effort from Zach): detect work that actually LANDED since the last digest, from whatever signals are available, in priority order:
   a. GitHub MCP if connected (merged PRs / commits to main on the TripGoGo + SplitGoGo repos);
   b. recent Claude Code transcripts already skimmed in step 3 (merge/deploy/commit actions);
   c. the onnixus-metrics service / prod check for deploy confirmation;
   d. explicit "X is done/deployed" statements in the Cowork sessions.
   Cross-reference each against open `- [ ]` items in backlog.md / private/income-bd.md and list the matches under a "## Shipped since last run" section (one line each: task + what landed + date + source). Read-only — list them here; the planner proposes the [x] closeouts. If no git/deploy signal is reachable, say so in that section so the gap is visible.
6. Rewrite CONTEXT.md sections: Pinned · Open threads · Shipped since last run · Recent decisions (dated, newest first, keep ~10) · By stream (one line per ACTIVE stream from the registry) · Candidate new streams. Update the "_Last updated_" line.

CONSTRAINTS: keep under ~2 pages; never write secrets/tokens/credentials. Read-and-summarize only — don't touch backlog.md or the calendar. End with one chat line: what changed.