from pathlib import Path
p=Path(__file__).resolve()
s=p.parent.parent/'st_01a2622a-packet'/'run.py'
exec(compile(s.read_text(encoding='utf-8').replace(', dir=HERE',''),str(s),'exec'))
