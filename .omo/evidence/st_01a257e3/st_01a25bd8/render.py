from pathlib import Path
from hashlib import sha256
from difflib import unified_diff
root=Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/Research')
payload=(Path(__file__).parent.parent/'t10-t11-narrow.apply_patch').read_text()
log=(Path(__file__).parent/'preflight.txt').read_text()
for block in payload.split('*** Update File: Research/')[1:]:
    p,*hunks=block.removesuffix('*** End Patch\n').split('\n@@\n')
    b=(root/p).read_bytes()
    if p.startswith('Records/Engineering/method-'):
        b=b.replace(b'or derived artifact.',b'or derived data.').replace(b'Check code, environment, configuration, universe, cutoff, seed, and output lineage',b'Check run identity, parentage, code/environment, universe, cutoff, seed, and output lineage')
    elif p not in ('index.md', 'Records/Tools/dataset-1c0e462a-ce4e-405d-9e8f-37f1572cb14d.md'):
        continue
    else:
        e=b'\r\n' if b'\r\n' in b else b'\n'
        before=sha256(b).hexdigest()
        assert p+' '+('CRLF' if e==b'\r\n' else 'LF')+' before='+before in log
        for h in hunks:
            old,new=[e.join(line[1:].encode() for line in h.splitlines() if not line.startswith(c)) for c in '+-']
            assert b.count(e+old+e)==1
            b=b.replace(e+old+e,e+new+e,1)
    print(p, sha256(b).hexdigest(), 'matches after', ('after='+sha256(b).hexdigest()) in log)
