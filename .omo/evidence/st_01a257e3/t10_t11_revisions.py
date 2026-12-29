import sys
from pathlib import Path

ROOT = Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/Research')
source = Path(__file__).with_name('t10-t11-revisions.py')
exec(compile(source.read_bytes(), str(source), 'exec'))
