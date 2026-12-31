"""Rebuild SimLingo's dev pool (H21b, seeds 24-26) inside an export from committed lists only. Run from the export's root."""
import json, os
if os.path.exists('.git') or os.path.exists('results/h21/h21b'): raise SystemExit('only in a new export: this would write over results/h21/h21b')
R = 'results/h21/'; F = R + 'robust-h21b/full/axes/'
failing = {r for a in json.load(open(F + 'b3_infraction.json'))['axes'] for r in a['rollouts']}
ids = open(R + 'reaudit-20261122-050757-21391/all-ids.txt').read().split()
os.makedirs(R + 'h21b/axes', exist_ok=True)
open(R + 'h21b/routes.jsonl', 'w').write(''.join(json.dumps({'id': i, 'success': i not in failing}) + '\n' for i in ids))
open(R + 'h21b/manifest.json', 'w').write(open(R + 'robust-h21b/manifest.json').read())
for name in os.listdir(F): open(R + 'h21b/axes/' + name, 'w').write(open(F + name).read())
print('ids', len(ids), 'failing', len(failing))
