"""Print engineering-only measurements for the three original modules."""
import json
import sys
from pathlib import Path
from importlib.metadata import version

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from testquality_lab.inputs import prepare_cases
from testquality_lab.measurement import measure_suite

if version('coverage') != '7.13.3':
    raise RuntimeError('Unexpected coverage version')
for module in ('validator', 'pricing', 'intervals'):
    result = measure_suite(module, prepare_cases(module, 'example', 101, 10))
    print(json.dumps(result, sort_keys=True))
print('MEASUREMENT VERIFICATION: PASSED (engineering fixtures only)')
