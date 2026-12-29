from pathlib import Path
from hashlib import sha256
from difflib import ndiff
repo = Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation')
p = 'Research/Records/Engineering/method-03263739-58e7-42eb-add6-83af3543779b.md'
orig = (repo.parent / 'llm-research-library-wave3' / p).read_bytes()
orig = orig.replace(b'fafe32a816d605902d85c5f5c339aa5644aab1f037db2cc6a888066fdfd0c3db',b'95b5e8e62750703ac7c5178af136827518fbdb0c446c7095db21acbe1c25914c').replace(b'[[Reproducible experiment tracking and trial comparison]]', b'[[method-2bf38767-1d9b-494c-b04b-6bf073c2f0c8|Reproducible experiment tracking and trial comparison]]')
assert sha256(orig).hexdigest()=='6ae04b2a75d97fbafac2f34689a26e102fc5d52f407910a6a06cce989c1a4925'
expected = orig.replace(b'95b5e8e62750703ac7c5178af136827518fbdb0c446c7095db21acbe1c25914c',b'3b9f9f7e68899ded011b0687a4c767ccd5f2398a4235ea88e9bfaff0e3666ffd').replace(b'fbb95ce9b141aebb003e4469134c47219fcb8962f7502571c45a428c3cf5ec5c',b'593096789f184c40250f53d312831a9015a1ed7ab114ddd0fe3c499d8f0c3dfd')
assert sha256(expected).hexdigest()=='e4fdbaeba68b9b3e5e5c18df067c2a1af37d94b1ff7c79502742e48bc3920464'
for line in ndiff((repo/p).read_text().splitlines(), expected.decode().splitlines()):
    if not line.startswith('  '): print(line)
