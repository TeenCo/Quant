from collections import Counter
from pathlib import Path
import csv, json, re

root=Path('Research')
a=Path('.omo/evidence/task-13')
read=lambda p:p.read_text(encoding='utf-8-sig')
metadata=lambda text:dict((k,json.loads(v)) for k,v in (ln.split(': ',1) for ln in text.split('---\n',2)[1].strip().splitlines()))
draft_text=read(a/'rendered-drafts.txt')
chunks=re.split(r'(?m)^---\n(?=schema_version: )',draft_text)[1:]
hist={Path(p).stem:(p,owner) for p,owner in re.findall(r'^absent (Records/.*\.md) <- (Markets/.*\.md)$',read(a/'recovery.txt'),re.M)}
assert len(chunks)==len(hist)==9
pin_mismatches=[]
for chunk in chunks:
    draft=metadata('---\n'+chunk)
    ident=draft['record_id']
    p,owner=hist[ident]
    live=metadata(read(root/p))
    same=live['revision_id']==draft['revision_id']
    if not same: pin_mismatches.append(p)
    print('TASK13',p,'owner='+owner,'draft_rev='+draft['revision_id'],'live_rev='+live['revision_id'],'same_declared_revision='+str(same))
assert not pin_mismatches

links=lambda t:{s.split('|',1)[0].split('#',1)[0].removesuffix('.md').strip() for s in re.findall(r'\[\[([^\]\n]+)\]\]',t)}
index=links(read(root/'index.md'))
for owner in re.findall(r'^overview (Markets/.*\.md)$',read(a/'recovery.txt'),re.M):
    overview=owner[:-3]; short=Path(owner).stem.casefold()
    present=overview in index or short in {s.casefold() for s in index}
    print('INDEX ROUTE',owner,present)

# Use two real links from the same vault and an unreachable control. This does not modify Markdown.
p='Markets/Options/Options.md'
actual=links(read(root/p))
positive='Implied volatility, variance risk premium and VIX'
negative='Volatility surface Greeks and event variance'
assert (root / ('Markets/Options/'+positive+'.md')).is_file()
assert (root / ('Markets/Options/'+negative+'.md')).is_file()
assert positive in actual and negative not in actual and ('Markets/Options/'+negative) not in actual
print('ROUTE CONTROL: present basename accepted; an existing destination with no link rejected:',p,positive,negative)
