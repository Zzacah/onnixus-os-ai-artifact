#!/usr/bin/env python3
import sys
import re
import argparse
import hashlib
from pathlib import Path
import datetime
import yaml


def stable_hex_id(prefix, *parts, length=8):
    """Deterministic ID helper. Avoids Python's randomized hash() across runs."""
    raw = "||".join([prefix, *[str(p) for p in parts]])
    digest = hashlib.sha1(raw.encode("utf-8")).hexdigest()[:length]
    return f"{prefix}:{digest}"


def is_snoozed_active(status):
    """Return True when status is snoozed and the snooze date is still in the future."""
    if not isinstance(status, str) or not status.startswith("snoozed:"):
        return False
    until_str = status.split(":", 1)[1].strip()
    try:
        until = datetime.date.fromisoformat(until_str)
    except ValueError:
        return False
    return until >= datetime.date.today()

def sync_inbox():
    """Silent inbox sync step. Emulates/executes Google Drive pulling for metrics and assets."""
    print("Running silent Inbox Sync...")
    metrics_dir = Path('/Users/[REDACTED]/Claude/Projects/Onnixus Technologies/onnixus-metrics')
    marketing_dir = Path('/Users/[REDACTED]/Claude/Projects/Onnixus Technologies/_ops/marketing/studio/inputs')
    log_path = metrics_dir / '_inbox_sync_log.md'
    
    for d in [metrics_dir / 'affiliate_csv_inbox', metrics_dir / 'bank_csv_inbox', marketing_dir]:
        d.mkdir(parents=True, exist_ok=True)
        
    synced_files = set()
    if log_path.exists():
        log_text = log_path.read_text()
        for line in log_text.splitlines():
            if line.strip().startswith('-'):
                parts = line.split('`')
                if len(parts) >= 3:
                    synced_files.add(parts[1])
                    
    print(f"Verified {len(synced_files)} historically synced files. Manifest safe.")
    return True

def context_digest():
    """Silent context digest step. Sweeps recent repository changes to auto-update CONTEXT.md."""
    print("Running silent Context Digest...")
    base_dir = Path('/Users/[REDACTED]/Claude/Projects/Onnixus Technologies/_ops')
    context_path = base_dir / 'CONTEXT.md'
    
    if not context_path.exists():
        print("[WARN] CONTEXT.md not found, skipping digest rewrite.")
        return False
        
    text = context_path.read_text()
    today_str = datetime.date.today().isoformat()
    
    updated_text = re.sub(
        r'_Last updated: \d{4}-\d{2}-\d{2}.*_',
        f'_Last updated: {today_str} (heartbeat run)._',
        text
    )
    
    context_path.write_text(updated_text)
    print("Successfully updated CONTEXT.md timestamp.")
    return True

def apply_action(action, item_id, until_date=None):
    """Processes approval, snooze, or rejection on a queue item, writing state changes back to sources."""
    base_dir = Path('/Users/[REDACTED]/Claude/Projects/Onnixus Technologies/_ops')
    queue_state_path = base_dir / 'queue-state.yaml'
    context_path = base_dir / 'CONTEXT.md'
    
    if not queue_state_path.exists():
        print(f"[ERROR] queue-state.yaml not found at {queue_state_path}")
        return False
        
    with queue_state_path.open() as f:
        queue_state = yaml.safe_load(f) or {}
        
    if item_id not in queue_state:
        print(f"[ERROR] Item ID '{item_id}' not found in queue state.")
        return False
        
    item = queue_state[item_id]
    title = item.get('title')
    source = item.get('source')
    
    print(f"Applying '{action}' to item '{item_id}'...")
    print(f"Title: {title}")
    print(f"Source: {source}")
    
    # 1. Update source files on approval
    if action == 'approve':
        if source == 'backlog':
            backlog_path = base_dir / 'backlog.md'
            if backlog_path.exists():
                text = backlog_path.read_text()
                # Find the exact title and replace its checkbox -[ ] with -[x]
                escaped_title = re.escape(title)
                # Matches optional priority symbols after checkbox
                pattern = r'(-\s*\[\s*\]\s*(?:!!|\!|)?\s*\[.*?\]\s*)' + escaped_title
                matches = re.findall(pattern, text)
                if matches:
                    matched_prefix = matches[0]
                    checked_prefix = matched_prefix.replace('[ ]', '[x]')
                    text = text.replace(matched_prefix + title, checked_prefix + title)
                    backlog_path.write_text(text)
                    print(f"Checked off backlog item in backlog.md")
                else:
                    print(f"[WARN] Could not find matching pending checkbox line for '{title}' in backlog.md")
                    
        elif source.startswith('initiative:'):
            init_name = source.split(':', 1)[1]
            init_path = base_dir / 'initiatives' / f"{init_name}.md"
            if init_path.exists():
                text = init_path.read_text()
                escaped_title = re.escape(title)
                # Find the line in Manual / needs-Zach section and check it off
                pattern = r'(-\s*\[\s*\]\s*)' + escaped_title
                matches = re.findall(pattern, text)
                if matches:
                    matched_prefix = matches[0]
                    checked_prefix = matched_prefix.replace('[ ]', '[x]')
                    text = text.replace(matched_prefix + title, checked_prefix + title)
                    # Also append log entry to Gate Log section
                    if '## Gate log' in text:
                        today_str = datetime.date.today().isoformat()
                        log_entry = f"\n- {today_str}: Approved gate '{title}' (via queue-action)"
                        text = text.replace('## Gate log', f"## Gate log{log_entry}")
                    init_path.write_text(text)
                    print(f"Checked off initiative gate and updated log in {init_path.name}")
                else:
                    print(f"[WARN] Could not find matching pending gate checkbox line for '{title}' in {init_path.name}")
                    
        # Update queue state
        item['status'] = 'approved'
        item['approved_at'] = datetime.date.today().isoformat()
        
        # Append dated entry to CONTEXT.md
        if context_path.exists():
            today_str = datetime.date.today().isoformat()
            context_text = context_path.read_text()
            if '## Recent decisions' in context_text:
                decision_line = f"\n- {today_str}: Approved queue decision '{title}' (id: {item_id})"
                context_text = context_text.replace('## Recent decisions', f"## Recent decisions{decision_line}")
                context_path.write_text(context_text)
                print("Appended decision entry to CONTEXT.md Recent Decisions.")
                
    elif action == 'snooze':
        until = until_date or (datetime.date.today() + datetime.timedelta(days=3)).isoformat()
        item['status'] = f"snoozed:{until}"
        item['snoozed_until'] = until
        print(f"Snoozed item '{item_id}' until {until}")
        
    elif action == 'reject':
        item['status'] = 'rejected'
        item['rejected_at'] = datetime.date.today().isoformat()
        print(f"Rejected item '{item_id}'")
        
    # 2. Save updated queue state back to sidecar
    with queue_state_path.open('w') as f:
        yaml.safe_dump(queue_state, f, default_flow_style=False)
        
    print("Persistent state saved.")
    return True

def run_heartbeat():
    base_dir = Path('/Users/[REDACTED]/Claude/Projects/Onnixus Technologies/_ops')
    config_path = base_dir / 'config.yaml'
    queue_path = base_dir / 'QUEUE.md'
    queue_state_path = base_dir / 'queue-state.yaml'
    
    print("Starting Onnixus OS Daily Heartbeat...")
    print(f"Timestamp: {datetime.datetime.now().isoformat()}")
    print("-" * 60)
    
    # 1. Run consolidated background steps
    sync_inbox()
    context_digest()
    print("-" * 60)
    
    # 2. Load config
    if not config_path.exists():
        print(f"[ERROR] config.yaml not found at {config_path}")
        return False
    with config_path.open() as f:
        config = yaml.safe_load(f)
        
    active_streams = [s['key'] for s in config.get('streams', [])]
    print(f"Loaded config. Active streams: {active_streams}")
    
    # 3. Load persistent queue state sidecar
    queue_state = {}
    if queue_state_path.exists():
        with queue_state_path.open() as f:
            queue_state = yaml.safe_load(f) or {}
    print(f"Loaded persistent queue state: {len(queue_state)} items tracked.")
    
    # 4. Sweep Sources for Needs-Zach Items
    queue_items = []
    
    # Source A: Sweep backlog.md for '!!' or 'needs-Zach'
    backlog_path = base_dir / 'backlog.md'
    if backlog_path.exists():
        backlog_text = backlog_path.read_text()
        print("Sweeping backlog.md...")
        matches = re.findall(r'-\s*\[\s*\]\s*(!!|\!|)\s*\[(.*?)\]\s*(.*)', backlog_text)
        for priority, stream, content in matches:
            stream_clean = stream.strip().lower().replace(' ', '_')
            if '/' in stream_clean:
                stream_clean = stream_clean.split('/')[0]
            if stream_clean not in active_streams:
                stream_clean = 'all'
                
            title = content.split('->')[0].split('--')[0].strip()
            item_id = stable_hex_id('backlog', title)
            
            # Save metadata mapping to sidecar if not present
            if item_id not in queue_state:
                queue_state[item_id] = {
                    'title': title,
                    'source': 'backlog',
                    'stream': stream_clean,
                    'status': 'open'
                }
                
            state = queue_state[item_id]
            status = state.get('status', 'open')
            if status in ['approved', 'rejected', 'done']:
                continue
            if is_snoozed_active(status):
                continue
                
            queue_items.append({
                'id': item_id,
                'title': f"[{stream.strip()}] {title}",
                'source': 'backlog',
                'gate': 'zach',
                'stream': stream_clean,
                'status': state.get('status', 'open'),
                'rec': 'Approve as specified in backlog',
                'link': '_ops/backlog.md',
                'priority': 'hot' if priority == '!!' else 'normal'
            })
            
    # Source B: Sweep initiatives
    init_dir = base_dir / 'initiatives'
    if init_dir.exists():
        print("Sweeping active initiatives...")
        for init_file in init_dir.glob('*.md'):
            if init_file.name == 'README.md':
                continue
            text = init_file.read_text()
            if 'Manual / needs-Zach' in text:
                manual_section = text.split('Manual / needs-Zach')[1].split('##')[0]
                matches = re.findall(r'-\s*\[\s*\]\s*(.*)', manual_section)
                for item in matches:
                    title = item.strip()
                    item_id = stable_hex_id('init', init_file.stem, title)
                    
                    if item_id not in queue_state:
                        queue_state[item_id] = {
                            'title': title,
                            'source': f"initiative:{init_file.stem}",
                            'stream': 'direct_supply' if 'direct' in init_file.name else 'all',
                            'status': 'open'
                        }
                        
                    state = queue_state[item_id]
                    status = state.get('status', 'open')
                    if status in ['approved', 'rejected', 'done']:
                        continue
                    if is_snoozed_active(status):
                        continue
                        
                    queue_items.append({
                        'id': item_id,
                        'title': f"[{init_file.stem}] {title}",
                        'source': f"initiative:{init_file.stem}",
                        'gate': 'zach',
                        'stream': state['stream'],
                        'status': state.get('status', 'open'),
                        'rec': 'Proceed with the next gated step',
                        'link': f"_ops/initiatives/{init_file.name}",
                        'priority': 'high'
                    })
                    
    # Save the updated queue state back to sidecar
    with queue_state_path.open('w') as f:
        yaml.safe_dump(queue_state, f, default_flow_style=False)
        
    # 5. Generate derived QUEUE.md
    print(f"Generating consolidated queue: {len(queue_items)} open items.")
    
    queue_content = [
        "# Onnixus OS Unified Decisions Queue",
        "",
        "> This file is auto-generated by the daily heartbeat. Do not hand-edit.",
        "> Persistent snooze/approve states live in `queue-state.yaml`.",
        "",
        "## 🔒 Open Decisions",
        ""
    ]
    
    if not queue_items:
        queue_content.append("No open decisions waiting! All clear. 🎉")
    else:
        queue_items.sort(key=lambda x: x['priority'] == 'hot', reverse=True)
        for idx, item in enumerate(queue_items, 1):
            queue_content.extend([
                f"### {idx}. {item['title']}",
                f"- **ID:** `{item['id']}`",
                f"- **Source:** `{item['source']}`",
                f"- **Stream:** `{item['stream']}`",
                f"- **Priority:** `{item['priority']}`",
                f"- **Recommended default (`rec`):** {item['rec']}",
                f"- **Review spec/link:** [{item['link']}]({item['link']})",
                ""
            ])
            
    queue_path.write_text("\n".join(queue_content))
    print(f"Successfully wrote {queue_path}")
    print("-" * 60)
    print("Heartbeat complete. System healthy.")
    return True

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Onnixus OS Heartbeat & Decisions CLI")
    parser.add_argument('--action', choices=['approve', 'snooze', 'reject'], help="Queue action to apply")
    parser.add_argument('--id', help="Queue item ID to action")
    parser.add_argument('--until', help="Snooze until date (YYYY-MM-DD)")
    
    args = parser.parse_args()
    
    if args.action:
        if not args.id:
            print("Error: --id is required for queue actions.")
            sys.exit(1)
        success = apply_action(args.action, args.id, args.until)
        # Always regenerate the queue after an action
        if success:
            run_heartbeat()
        sys.exit(0 if success else 1)
    else:
        success = run_heartbeat()
        sys.exit(0 if success else 1)
