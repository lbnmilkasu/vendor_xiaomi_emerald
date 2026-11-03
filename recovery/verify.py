#!/usr/bin/env python3
"""Verify byte provenance and generated build references (no Android build needed)."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import re

root = Path(__file__).resolve().parents[1]
records = json.loads((root/'recovery/provenance.json').read_text())
errors = []
for row in records:
    p = root/row['path']
    if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != row['sha256']:
        errors.append('Hash mismatch/missing: '+row['path'])
bp = (root/'Android.bp').read_text()
mk = (root/'emerald-vendor.mk').read_text()
names = re.findall(r'^    name: "([^"]+)"',bp,re.M)
for name, count in Counter(names).items():
    if count > 1: errors.append('Duplicate module: '+name)
refs = set(re.findall(r'"(proprietary/[^"]+)"',bp))
refs.update(re.findall(r'vendor/xiaomi/emerald/(proprietary/[^:\s]+):',mk))
for ref in sorted(refs):
    if not (root/ref).is_file(): errors.append('Build reference missing: '+ref)
expected = {r['path'] for r in records if r['path'].startswith('proprietary/')}
for ref in sorted(expected-refs): errors.append('Blob not referenced in build: '+ref)
if re.search(r' /\n',mk): errors.append('Invalid make continuation')
if '\\' in bp: errors.append('Windows path in Blueprint')
summary = dict(provenance_files=len(records),blob_files=len(expected),firmware_files=sum(r['path'].startswith('radio/') for r in records),
               build_blob_references=len(refs),modules=len(names),errors=errors,
               scope='Static verification only; not an Android build or device boot test.')
(root/'recovery/verification.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
raise SystemExit(bool(errors))
