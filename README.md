# Onnixus OS: AI-assisted operations layer (artifact)

## What it is
Onnixus OS is an AI-assisted operating layer for multi-brand execution. It combines:
- a single heartbeat runner for background automation
- a unified decision queue for human approvals
- a no-deploy content pack release path for coordinated launches

## Why it exists
Before this, operations were split across multiple agent outputs and manual launch sequences. The system was technically capable but attention-expensive. Onnixus OS consolidates operational state so one planner view can drive decisions and execution.

## Working components
1. **Heartbeat orchestration**
   - File: `_ops/dev/heartbeat.py`
   - Purpose: run silent background tasks, refresh queue state, support queue actions.

2. **Unified queue surface**
   - File: `_ops/QUEUE.md`
   - Purpose: single decision inbox with stable IDs and actionable defaults.

3. **No-deploy content packs**
   - Files:
     - `_ops/dev/run_trip_content_pack.py`
     - `_ops/marketing/packs/manifests/chicago-groups-v1.yaml`
   - Purpose: coordinate trip + guide + social release without deploy cycles.

## Example command (real)
```bash
python3 '_ops/dev/run_trip_content_pack.py' \
  --manifest '_ops/marketing/packs/manifests/chicago-groups-v1.yaml' \
  --mode dry-run
```

## Problem solved
The system removes coordination overhead from repeated launches by turning scattered automation into one approval surface and one deterministic release path.

## Tradeoff handled in practice
I optimized for reliability under real cost/latency limits by moving repetitive background work to scripts and lower-cost model tiers, while keeping higher-quality models for user-facing synthesis and decision recommendations.
