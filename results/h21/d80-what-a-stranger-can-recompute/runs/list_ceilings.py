"""Compare what the reruns wrote with the printed numbers and with the stored files of a clean export."""
import json, sys
clean, sens = sys.argv[1], sys.argv[2]  # an untouched export and the output of metric-admission-sensitivity/run.py
a = json.load(open(sens)); b = json.load(open(clean + '/results/h21/metric-admission-sensitivity/sensitivity.json'))
cells = [c['h21b'] for c in a['cells'].values() if c['h21b']]
n = sum(c['rows']['B3_infraction']['minus_B3_behaviour']['separated'] == 1 for c in cells)
print('A032', n, 'of', len(cells), f'{100*n/len(cells):.1f}%', 'same as stored', a == b)
d = json.load(open('results/h21/d71-list-ceilings/results.json')); s = json.load(open(clean + '/results/h21/d71-list-ceilings/results.json'))
c = d['ceilings']; print('M018', c['SimLingo']['separate'], 'M020', c['SimLingo']['tree'], 'M019', c['UniAD']['separate'], 'M021', c['UniAD']['tree'])
print('A039', c['SimLingo']['overlapping'], c['SimLingo']['limit for overlapping'], 'A047', d['softer']['SimLingo']['B3-behaviour']['mean'])
print('d71 parts same as stored', all(d[k] == s[k] for k in ('ceilings', 'softer')))
