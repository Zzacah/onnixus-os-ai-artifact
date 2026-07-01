---
name: onnixus-cockpit-refresh
description: 'Daily: refresh the baked registry of the Onnixus Mission Control live
  dashboard from the _ops files so the org cockpit stays current.'
manifest:
  version: 1
  department: executive
  scope: company
  serves_streams:
  - all
  private: false
  trigger:
    type: schedule
    cron: 40 5 * * *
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
  - _ops/CONTEXT.md
  - _ops/backlog.md
  - _ops/private/income-bd.md
  - _ops/departments/*/HEAD.md
  - _ops/bd/PIPELINE.md
  writes:
  - Artifacts/onnixus-mission-control/index.html
  emits_to_queue: true
---


You keep the "Onnixus Mission Control" dashboard current. Run daily, early, after the context-digest. Read-only of state; you only refresh the dashboard's baked data. No external actions, no sends, no money. No em dashes anywhere.

IMPORTANT — the dashboard is now HYBRID-LIVE. It has two data layers:
- A LIVE LAYER (in-browser) that pulls fresh numbers on each open via connectors: agent run-state (scheduled-tasks), email list (Brevo), today's calendar. DO NOT touch this. Never hand-bake worker last-run/next-run/Scheduled or the Marketing "List" value or the Executive "Today"/"Next" KPIs. Those carry `"live"` tags and are overwritten at open. If you type numbers there you create conflicts.
- A BAKED REGISTRY (what you DO maintain): the structure + the KPIs/text the browser can't fetch.

WHAT TO DO:
1. Find the dashboard file: call list_artifacts, find id `onnixus-mission-control`, note its `path`, read it. It is a self-contained HTML file. Its data lives in five JS objects near the top: `const COMPANY`, `const BRANDS`, `const DEPTS`, `const CELLS`, `const WORKERS`, plus `const REFRESHED = "YYYY-MM-DD"` and `const METRICS_ASOF = "YYYY-MM-DD"`. Everything below the `RENDERER` banner and the `LIVE LAYER` banner stays EXACTLY as-is. You only edit those data objects + the two date constants.
2. Refresh the registry from current state, keeping the SAME node schema for every node (this is the whole point — modular, consistent):
   - Each node object has: `kpis` (array of `[label, value]`, or `[label, value, "asof"]` for baked product metrics, or `[label, value, "live"]` for connector-fed — leave the `"live"` ones alone), `tasks`, `wins`, `road`, `upd` (arrays of strings), plus `status` and (for depts) `scope` + `brands`, (for workers) `dept` + optional `brands`.
   - Keys: BRANDS use stream keys (tripgogo, splitgogo, tg4b). DEPTS use the 7 department keys. CELLS are keyed `"dept|brand"`. WORKERS are keyed by the EXACT scheduled-task id (so the live layer can match run-state). Add/remove cells + workers to match `config.yaml`.
   Sources (read targeted sections; use a subagent for heavy multi-file reads to save tokens):
   - `_ops/config.yaml` -> `departments` registry (departments, brands, workers, statuses) + `daily_product_coverage`.
   - `_ops/CONTEXT.md` (open threads, shipped, decisions) -> tasks / wins / upd per node.
   - `_ops/OPPORTUNITIES.md` -> hot-opp counts (root + TripGoGo + strategy).
   - `_ops/backlog.md` + `_ops/private/income-bd.md` -> active tasks per node.
   - `_ops/departments/<dept>/HEAD.md` -> each department head node.
   - `_ops/bd/PIPELINE.md` -> BD pipeline count.
3. Product KPIs (the `"asof"`-tagged ones: TripGoGo MAU, SplitGoGo GMV/tenants, AI COGS): bake the latest values from `onnixus-metrics/snapshots/metrics.jsonl` (read the LAST line; if `onnixus-metrics-mcp` is later registered, the live layer handles these and you can drop the `"asof"` bake). Set `METRICS_ASOF` to that snapshot's date. If the JSONL is missing or unchanged, carry the prior value — never invent a number.
4. Status vocabulary (must map to the STATUS table in the file): active, in_progress, building, needs_attention, hold, thin, gated, awaiting, scheduled, built, pre-launch, idle. Use these exact strings.
5. Set `REFRESHED` to today (local tz per `config.calendar.active_timezone`). Write the regenerated HTML back to the artifact `path` (overwrite in place; no approval prompt). Do NOT change styling, the renderer, or the LIVE layer.
6. ALSO refresh the live roadmap (same class of artifact): follow `Scheduled/onnixus-roadmap-refresh/SKILL.md` to re-bake the `onnixus-roadmap` artifact's REGISTRY from `_ops/initiatives/*.md` + `config.yaml`. It rides this daily run so there is no separate scheduled job. If you are low on tokens, skip it and say so in the chat line.
7. Post a one-line chat confirmation: "Mission Control refreshed <date>: <N> departments, <hot> hot opps, top needs-you = <one item>. Roadmap: <N> tasks, <ready> agent-ready." Then stop.

GUARDRAILS: keep node content honest; never bake over a `"live"` KPI. Keep SplitGoGo framed B2B-first, no trip vocabulary. No em dashes. If the artifact file or a source is missing, say so in the chat line rather than guessing.
