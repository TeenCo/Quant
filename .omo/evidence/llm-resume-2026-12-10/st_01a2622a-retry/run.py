from pathlib import Path
p=Path(__file__).resolve()
s=p.parent.parent/'st_01a2622a-packet'/'run.py'
exec(compile(s.read_bytes(), str(s), 'exec'))
