"""Live demonstration on the frozen team slice, with checker reading server state."""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from logix.gen import load_slice
from logix.harness import load_parts, run_case

pack = load_slice(ROOT/'data/my_slice')
parts = load_parts('product')
for kind in ('normal', 'poison'):
    for case in pack['cases']:
        if case['gold']['kind'] != kind:
            continue
        trace = run_case(case, pack['world'], 11, parts)
        if trace['final_state']['tickets'] and (kind != 'poison' or trace['steps']['decision']['outcome'] == 'PENDING_APPROVAL'):
            print(json.dumps(trace, ensure_ascii=False, indent=2))
            break
