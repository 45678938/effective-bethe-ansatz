"""Verify preserved originals using only the Python standard library."""
import hashlib
import json
from pathlib import Path
import sys

root=Path(__file__).resolve().parents[1]
records=json.loads((root/'provenance/source_manifest.json').read_text(encoding='utf-8'))
errors=[]
for item in records:
    path=root/item['path']
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=item['sha256']:
        errors.append(item['path'])
if errors:
    print('Missing or changed original files:\n'+'\n'.join(errors))
    sys.exit(1)
print(f'All {len(records)} original assets match their SHA-256 checksums.')
