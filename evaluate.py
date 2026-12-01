"""Compare output with hand-labelled synthetic fixtures; report mismatches, not a pass threshold."""
import csv
from triage import ROOT, run

rows = {r['file']: r for r in run(ROOT / 'samples', ROOT / 'results.csv')}
with (ROOT / 'expected.csv').open(newline='', encoding='utf-8') as f:
    expected = list(csv.DictReader(f))
fields = ('sender', 'company', 'request_type', 'urgency')
assert set(rows) == {r['file'] for r in expected}, 'Missing or extra output rows'
for field in fields:
    wrong = [(r['file'], r[field], rows[r['file']][field]) for r in expected if r[field] != rows[r['file']][field]]
    print(f'{field}: {len(expected)-len(wrong)}/{len(expected)} correct')
    for name, want, got in wrong:
        print(f'  {name}: expected {want}; got {got}')
complete = sum(all(r[k] == rows[r['file']][k] for k in fields) for r in expected)
print(f'All four fields correct: {complete}/{len(expected)}')
print(f'Review flags: {sum(r["decision"] == "Review" for r in rows.values())}/{len(expected)}')
