#!/usr/bin/env python3
from pathlib import Path
from collections import Counter
import hashlib,json,re,sys
OUT=Path(__file__).resolve().parents[1]
records=json.loads((OUT/'recovery/provenance.json').read_text())
errors=[]
for r in records:
    p=OUT/r['path']
    if not p.is_file():errors.append('Missing: '+r['path']);continue
    if hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:errors.append('Hash mismatch: '+r['path'])
bp=(OUT/'Android.bp').read_text();mk=(OUT/'emerald-vendor.mk').read_text()
refs=set(re.findall(r'"(proprietary/[^"\n]+)"',bp))
refs.update(re.findall(r'vendor/xiaomi/emerald/(proprietary/[^:\s]+):',mk))
for ref in refs:
    if not (OUT/ref).is_file():errors.append('Missing build reference: '+ref)
expected={r['path'] for r in records}
for ref in expected-refs:errors.append('Not referenced in build: '+ref)
names=re.findall(r'^    name: "([^"]+)"',bp,re.M)
for name,count in Counter(names).items():
    if count>1:errors.append('Duplicate module: '+name)
firmware_path=OUT/'recovery/firmware-provenance.json'
firmware=json.loads(firmware_path.read_text()) if firmware_path.exists() else []
radio_mk=(OUT/'Android.mk').read_text()
board_mk=(OUT/'BoardConfigVendor.mk').read_text()
for row in firmware:
    p=OUT/row['path']
    if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=row['sha256']:
        errors.append('Firmware missing/hash mismatch: '+row['path']);continue
    expected_rule='radio/'+p.name+','+hashlib.sha1(p.read_bytes()).hexdigest()
    if expected_rule not in radio_mk:errors.append('Firmware rule missing/hash mismatch: '+row['path'])
    if p.stem not in board_mk:errors.append('Firmware AB partition missing: '+p.stem)
missing=json.loads((OUT/'recovery/missing-files.json').read_text())
summary=dict(recovered_unique_files=len(records),build_references=len(refs),modules=len(names),integrity_errors=errors,missing_from_original_list=len(missing),firmware_recovered=len(firmware)==11,firmware_files=len(firmware),status='INCOMPLETE' if missing else 'STATIC_CHECKS_ONLY',scope='No Android build or boot test performed. Integrity does not imply completeness or bootability.')
(OUT/'recovery/verification.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
raise SystemExit(1 if errors else 0)
