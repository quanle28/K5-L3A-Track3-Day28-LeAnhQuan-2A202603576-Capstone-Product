"""Save machine-generated measurements after run.py all; never edit results by hand."""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
name = sys.argv[1]
dest = root / 'submission' / 'evidence' / name
dest.mkdir(parents=True, exist_ok=True)
for filename in ('cp1_contracts.json', 'cp2_chain.json', 'cp3_attribution.json', 'cp4_compare.json', 'run_status.json'):
    (dest / filename).write_bytes((root / 'results' / filename).read_bytes())
print(name, json.loads((dest / 'cp2_chain.json').read_text(encoding='utf-8'))['after']['pass_hat_k'])
