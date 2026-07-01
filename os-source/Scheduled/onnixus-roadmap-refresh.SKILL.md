---
name: onnixus-roadmap-refresh
description: Re-bake the Onnixus OS live roadmap (artifact `onnixus-roadmap`) from the initiative task-DAGs + config so the dependency map and frontier board stay current. On-demand ("refresh the roadmap") and ridden daily by onnixus-cockpit-refresh.
---

You keep the "Onnixus OS — Live Roadmap" current. Read-only of state; you only refresh the roadmap's baked registry. No external actions, no sends, no money. No em dashes anywhere.

WHAT THIS IS
The roadmap is a self-contained HTML artifact (Cowork id `onnixus-roadmap`; a mirror lives at `Artifacts/onnixus-roadmap.html`). It renders the cross-initiative task graph two ways (dependency map + frontier board), with a brand<->department lane toggle. Readiness is COMPUTED in the browser from the dependency graph, so you never hand-set "ready" or "blocked" — you only supply the raw tasks, their `deps`, file `status`, and `gate`. The view derives the rest:
- green "ready" = every prerequisite is done AND gate is auto/none (an agent can act now)
- amber "gated" = prerequisites done but gate is zach/counsel/security/external (needs Zach)
- blue = in_progress · red = blocked (a prerequisite isn't done) · gray = done

WHAT TO DO
1. Locate the artifact: call list_artifacts, find id `onnixus-roadmap`, note its `path`, read it. The ONLY thing you edit is the `const REGISTRY = { ... };` object near the top (and its `generated:` date). Everything below the `meta` banner (renderer, layout, drawer) stays EXACTLY as-is.
2. Re-bake `REGISTRY.initiatives` from source (use a subagent for the multi-file read to save tokens):
   - `_ops/config.yaml` -> `governance.active_initiatives` is the list of initiatives to include; `departments` gives the dept keys + which agent owns what.
   - For each `_ops/initiatives/<name>.md`: read its Objective, the OKR table (-> `krs`), and every task in the stage blocks. Per task capture: `id` (EXACT slug so deps resolve), `title`, `dept` (owning department key, or null), `agent` (owning agent or null), `priority` (`!!`/`!`/null), `status` (done|in_progress|blocked|ready|null — copy the file's literal state), `gate` (auto|zach|counsel|security|external|null), `deps` (array of task ids, EXACT), `exit` (the exit criterion / latest status line).
   - Set each initiative's `brand` from its stream: tripgogo/splitgogo/tg4b map to themselves; holdco for cross/finance-stack; personal for personal-finance.
   - Initiative formats differ (direct-supply + tripgogo-conversion use inline `[ID] ... owner: ... status: ... depends_on: [...] gate: ...` code blocks; finance-stack uses `- [x] Pn ...  status: · gate:` checkboxes). Parse both; do not invent tasks or deps.
3. Set `REGISTRY.generated` to today (local tz per `config.calendar.active_timezone`). Keep the SAME task schema for every task (this is the point: one consistent model). Do not edit the BRANDS/DEPTS/STATUS_META maps or any code.
4. Write the regenerated HTML back to BOTH the artifact `path` (overwrite in place, no approval prompt) and the `Artifacts/onnixus-roadmap.html` mirror, so they don't diverge.
5. Sanity-check before finishing: every `deps` id must exist in the task set or be an obvious external (the renderer shows unknown deps as "(external)"); there must be no dependency cycle. If a source initiative file or the artifact is missing, say so in the chat line rather than guessing.
6. Post a one-line confirmation: "Roadmap refreshed <date>: <N> tasks, <ready> agent-ready, <gated> need-you, top ready = <id>." Then stop.

GUARDRAILS: keep task content honest; copy file `status` literally and let the view compute readiness. SplitGoGo stays B2B-first, no trip vocabulary. No em dashes. This procedure never edits the initiative files themselves — it only reads them.
