"""Submission supplement for the user-confirmed one-person exception.

This does not replace or modify run.py submit-check. It verifies local video
evidence without claiming that a hosted URL or a group of three exists.
"""
import json
import subprocess
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run
from starter.readiness import readiness_gate

assert run.frozen_ok() == [], 'Frozen files changed'
pack, actual, frozen = run.slice_sha()
assert actual == frozen
status = json.loads((ROOT/'results/run_status.json').read_text(encoding='utf-8'))
assert all(v == 'ok' for v in status['steps'].values())
gate = json.loads((ROOT/'results/cp5_readiness.json').read_text(encoding='utf-8'))
assert gate['gate'] == readiness_gate(gate['dossier'])
assert gate['gate']['decision'] == 'READY'
for name in ('REPORT.md','READINESS.md','DEMO_SCRIPT.md','INDIVIDUAL/2202603576.md'):
    assert '_(điền)_' not in (ROOT/'submission'/name).read_text(encoding='utf-8')
probe = subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','json',
                        str(ROOT/'submission/DEMO_BACKUP.mp4')], capture_output=True, text=True, check=True)
duration = float(json.loads(probe.stdout)['format']['duration'])
assert 0 < duration <= 360
print(f'PASS: frozen manifest, pipeline, READY, completed documents, local video {duration:.1f}s.')
print('One-person exception: confirmed by learner. Video is committed to GitHub; see DEMO_SCRIPT.md.')
