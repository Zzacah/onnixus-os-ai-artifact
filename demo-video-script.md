# Loom demo script (2 to 3 minutes)

## Goal
Show one real AI-built artifact, what it automates, and the practical tradeoff.

## Runtime target
- 2:15 to 2:45 total

## Shot list + talk track

### 1) 0:00 to 0:20 - Intro
"Hi, I am Zach. This is Onnixus OS, an AI-assisted operations layer I built to run multi-brand workflows with one heartbeat and one decision queue."

Screen:
- Open `_ops/QUEUE.md`
- Show open decisions section

### 2) 0:20 to 1:05 - Problem and workflow
"The problem was attention fragmentation. Multiple background agents were producing scattered pings and manual release steps across product content, guides, and social. I consolidated this into one daily planner surface powered by a unified queue and deterministic heartbeat runs."

Screen:
- Open `_ops/dev/heartbeat.py`
- Open `Scheduled/onnixus-daily-planner/SKILL.md` section with queue integration

### 3) 1:05 to 1:45 - Working artifact proof
"I added a no-deploy content pack runner so a trip, its guide, and social post can be coordinated without shipping code."

Screen:
- Open `_ops/dev/run_trip_content_pack.py`
- Open `_ops/marketing/packs/manifests/chicago-groups-v1.yaml`
- Run dry-run command and show success output

Command:
```bash
python3 '_ops/dev/run_trip_content_pack.py' \
  --manifest '_ops/marketing/packs/manifests/chicago-groups-v1.yaml' \
  --mode dry-run
```

### 4) 1:45 to 2:20 - Cost/latency tradeoff
"The practical tradeoff was quality versus operating cost and latency. I moved repetitive background tasks to deterministic scripts and smaller model tiers, then used stronger models only for decision synthesis where quality has highest leverage."

Screen:
- Open fallback config in `~/.hermes/config.yaml` (show chain briefly)
- Return to queue/planner to show final operator experience

### 5) 2:20 to 2:35 - Close
"This system reduced noise, improved release reliability, and made operations easier to run day to day."

## Recording tips
- Keep cursor slow and deliberate.
- Zoom UI to 110%-125% before recording.
- Avoid notifications/popups.
- Keep terminal font large enough for mobile reviewers.
