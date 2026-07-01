#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path

ARTIFACTS_SRC = Path('/Users/zachscott/Claude/Artifacts')
OPS_SRC = Path('/Users/zachscott/Claude/Projects/Onnixus Technologies/_ops')
SCHEDULED_SRC = Path('/Users/zachscott/Claude/Scheduled')
DST = Path('/Users/zachscott/Claude/Projects/Onnixus Technologies/_ops/careers/smartcat-5838436004/public-artifact-repo')

ARTIFACT_FILES = [
    ('onnixus-mission-control/index.html', 'artifacts/onnixus-mission-control.html'),
    ('onnixus-os-architecture/index.html', 'artifacts/onnixus-os-architecture.html'),
    ('onnixus-roadmap/index.html', 'artifacts/onnixus-roadmap.html'),
]

OPS_FILES = [
    ('AGENTS.md', 'os-source/_ops/AGENTS.md'),
    ('STANDARD_AGENT_PREAMBLE.md', 'os-source/_ops/STANDARD_AGENT_PREAMBLE.md'),
    ('config.yaml', 'os-source/_ops/config.yaml'),
    ('dev/heartbeat.py', 'os-source/_ops/dev/heartbeat.py'),
]

SCHEDULED_FILES = [
    ('onnixus-daily-planner/SKILL.md', 'os-source/Scheduled/onnixus-daily-planner.SKILL.md'),
    ('onnixus-context-digest/SKILL.md', 'os-source/Scheduled/onnixus-context-digest.SKILL.md'),
    ('onnixus-cockpit-refresh/SKILL.md', 'os-source/Scheduled/onnixus-cockpit-refresh.SKILL.md'),
    ('onnixus-content-engine/SKILL.md', 'os-source/Scheduled/onnixus-content-engine.SKILL.md'),
    ('onnixus-roadmap-refresh/SKILL.md', 'os-source/Scheduled/onnixus-roadmap-refresh.SKILL.md'),
    ('onnixus-strategy-research/SKILL.md', 'os-source/Scheduled/onnixus-strategy-research.SKILL.md'),
    ('onnixus-inbox-sync/SKILL.md', 'os-source/Scheduled/onnixus-inbox-sync.SKILL.md'),
    ('onnixus-initiative-executor/SKILL.md', 'os-source/Scheduled/onnixus-initiative-executor.SKILL.md'),
]

# Generic + token patterns
REPLACERS: list[tuple[str, re.Pattern[str], str]] = [
    ('absolute_user_path', re.compile(r'/Users/[A-Za-z0-9._-]+'), '/Users/[REDACTED]'),
    ('email', re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'), '[REDACTED_EMAIL]'),
    ('api_key_like', re.compile(r'(?i)(api[_-]?key\s*[:=]\s*["\']?)[A-Za-z0-9_\-]{8,}'), r'\1[REDACTED]'),
    ('bearer', re.compile(r'(?i)(bearer\s+)[A-Za-z0-9._\-]{10,}'), r'\1[REDACTED]'),
    ('private_key_block', re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----'), '[REDACTED_PRIVATE_KEY_BLOCK]'),
    ('github_pat', re.compile(r'\bghp_[A-Za-z0-9]{20,}\b'), '[REDACTED_GITHUB_TOKEN]'),
    ('openai_sk', re.compile(r'\bsk-[A-Za-z0-9]{16,}\b'), '[REDACTED_API_TOKEN]'),
    ('aws_access_key', re.compile(r'\bAKIA[0-9A-Z]{16}\b'), '[REDACTED_AWS_KEY]'),
    ('slack_token', re.compile(r'\bxox[baprs]-[A-Za-z0-9-]{10,}\b'), '[REDACTED_SLACK_TOKEN]'),
    ('percent', re.compile(r'\d+(?:\.\d+)?%'), '[REDACTED_PERCENT]'),
]

# Business-sensitive language that should not be public verbatim
SENSITIVE_PHRASES = [
    'sent to Luis',
    'out of budget',
    'merchant-of-record',
    'active/30d',
    'equity structure drafted',
    'redline package',
    'binding constraint is acquisition + retention',
]

# Keep exports useful, but avoid giant/unbounded dumps
MAX_LINES = {
    '.html': 5000,
    '.md': 700,
    '.yaml': 700,
    '.py': 500,
}


def sanitize(text: str) -> tuple[str, dict[str, int]]:
    stats: dict[str, int] = {}
    out = text

    for name, pattern, repl in REPLACERS:
        out, n = pattern.subn(repl, out)
        if n:
            stats[name] = stats.get(name, 0) + n

    phrase_hits = 0
    lowered = out.lower()
    for phrase in SENSITIVE_PHRASES:
        if phrase.lower() in lowered:
            out = re.sub(re.escape(phrase), '[REDACTED_SENSITIVE_DETAIL]', out, flags=re.IGNORECASE)
            phrase_hits += 1
            lowered = out.lower()
    if phrase_hits:
        stats['sensitive_phrase'] = phrase_hits

    return out, stats


def bounded_text(path: Path, text: str) -> str:
    ext = path.suffix.lower()
    limit = MAX_LINES.get(ext)
    if not limit:
        return text
    lines = text.splitlines()
    if len(lines) <= limit:
        return text
    head = lines[: limit // 2]
    tail = lines[-(limit // 2) :]
    return '\n'.join(head + ['', f'# [TRUNCATED: {len(lines)-len(head)-len(tail)} lines omitted]', ''] + tail) + '\n'


def export_group(base: Path, pairs: list[tuple[str, str]], report: dict, group_name: str) -> None:
    for src_rel, dst_rel in pairs:
        src = base / src_rel
        dst = DST / dst_rel
        if not src.exists():
            report['outputs'].append({
                'group': group_name,
                'source': str(src),
                'dest': str(dst),
                'missing': True,
            })
            continue

        raw = src.read_text(encoding='utf-8', errors='replace')
        raw = bounded_text(src, raw)
        clean, stats = sanitize(raw)

        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(clean, encoding='utf-8')

        report['outputs'].append({
            'group': group_name,
            'source': str(src),
            'dest': str(dst),
            'bytes': dst.stat().st_size,
            'replacements': stats,
        })


def write_index() -> None:
    index = DST / 'index.html'
    index.write_text(
        '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Onnixus OS — Real Artifact Export (Sanitized)</title>
<style>
  body{font-family:-apple-system,Segoe UI,Inter,sans-serif;margin:26px;background:#0f1115;color:#e8ecf3;line-height:1.45}
  a{color:#7cb8ff} li{margin:8px 0} code{background:#1c212b;padding:2px 6px;border-radius:6px}
</style>
</head><body>
<h1>Onnixus OS — Real Artifact Export (Sanitized)</h1>
<p>Public-safe export generated from the real local Onnixus OS files, with redaction applied.</p>

<h2>Live Artifacts (real pages)</h2>
<ul>
  <li><a href="artifacts/onnixus-mission-control.html">Onnixus Mission Control</a></li>
  <li><a href="artifacts/onnixus-os-architecture.html">Onnixus OS Architecture</a></li>
  <li><a href="artifacts/onnixus-roadmap.html">Onnixus Live Roadmap</a></li>
</ul>

<h2>OS Source (sanitized excerpts)</h2>
<ul>
  <li><a href="os-source/_ops/AGENTS.md">_ops/AGENTS.md</a></li>
  <li><a href="os-source/_ops/STANDARD_AGENT_PREAMBLE.md">_ops/STANDARD_AGENT_PREAMBLE.md</a></li>
  <li><a href="os-source/_ops/config.yaml">_ops/config.yaml</a></li>
  <li><a href="os-source/_ops/dev/heartbeat.py">_ops/dev/heartbeat.py</a></li>
</ul>

<h2>Scheduled Agent Prompts (sanitized excerpts)</h2>
<ul>
  <li><a href="os-source/Scheduled/onnixus-daily-planner.SKILL.md">onnixus-daily-planner/SKILL.md</a></li>
  <li><a href="os-source/Scheduled/onnixus-context-digest.SKILL.md">onnixus-context-digest/SKILL.md</a></li>
  <li><a href="os-source/Scheduled/onnixus-cockpit-refresh.SKILL.md">onnixus-cockpit-refresh/SKILL.md</a></li>
  <li><a href="os-source/Scheduled/onnixus-content-engine.SKILL.md">onnixus-content-engine/SKILL.md</a></li>
  <li><a href="os-source/Scheduled/onnixus-roadmap-refresh.SKILL.md">onnixus-roadmap-refresh/SKILL.md</a></li>
  <li><a href="os-source/Scheduled/onnixus-strategy-research.SKILL.md">onnixus-strategy-research/SKILL.md</a></li>
  <li><a href="os-source/Scheduled/onnixus-inbox-sync.SKILL.md">onnixus-inbox-sync/SKILL.md</a></li>
  <li><a href="os-source/Scheduled/onnixus-initiative-executor.SKILL.md">onnixus-initiative-executor/SKILL.md</a></li>
</ul>

<p>Redaction summary: <a href="sanitization-report.json">sanitization-report.json</a></p>
</body></html>
''',
        encoding='utf-8',
    )


def main() -> None:
    report = {
        'generated_from': {
            'artifacts': str(ARTIFACTS_SRC),
            '_ops': str(OPS_SRC),
            'scheduled': str(SCHEDULED_SRC),
        },
        'outputs': [],
    }

    export_group(ARTIFACTS_SRC, ARTIFACT_FILES, report, 'artifacts')
    export_group(OPS_SRC, OPS_FILES, report, 'os-source')
    export_group(SCHEDULED_SRC, SCHEDULED_FILES, report, 'scheduled')
    write_index()

    report_path = DST / 'sanitization-report.json'
    report_path.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
