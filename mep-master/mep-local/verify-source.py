#!/usr/bin/env python3
"""Confirm upstream files remain byte-for-byte unchanged; ignore only mep-local/."""
import hashlib
import json
from pathlib import Path
base = Path(__file__).resolve().parent
root = base.parent
baseline = json.loads((base / 'source-baseline.sha256.json').read_text())
current = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
           for p in root.rglob('*') if p.is_file() and base not in p.parents}
changed = sorted(k for k in baseline if current.get(k) != baseline[k])
added = sorted(set(current) - set(baseline))
if changed or added:
    print('Changed/missing source files:', changed)
    print('New files outside mep-local:', added)
    raise SystemExit(1)
print(f'PASS: {len(baseline)} original files unchanged; additions confined to mep-local/.')
