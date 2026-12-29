from pathlib import Path
from difflib import SequenceMatcher
import subprocess, sys
p = Path(__file__).resolve().parents[1] / 'st_01a257e3/st_01a25bd8/inspect-card.py'
lines = subprocess.check_output((sys.executable, '-B', '-X', 'utf8', str(p)), encoding='utf-8').splitlines()
old = [x[2:] for x in lines if x.startswith('+ ')]
new = [x[2:] for x in lines if x.startswith('- ')]
for a,b in zip(old,new,strict=True):
    aw, bw = a.split(), b.split()
    for tag,i,j,k,l in SequenceMatcher(None,aw,bw,autojunk=False).get_opcodes():
        if tag != 'equal': print(tag, repr(' '.join(aw[i:j])), '->', repr(' '.join(bw[k:l])))
