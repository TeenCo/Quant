from pathlib import Path
p=Path(__file__).with_name('st_01a26118-draft.py')
s=p.read_text(encoding='utf-8').replace('rev=revision_for(s);','rev=revision_for(s.replace("PENDING", "sha256:"+"0"*64));'); exec(compile(s,str(p),'exec'))