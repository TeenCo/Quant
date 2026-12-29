from pathlib import Path
HERE=Path(__file__).resolve().parent
where=HERE
b=HERE.parent/'run-controls.py'
exec(compile(b.read_text(encoding='utf-8').split('\nbefore = state()')[0],str(b),'exec'))
HERE=where
original=subprocess.run
def trace(argv,**kwargs):
    print(json.dumps(argv),flush=True)
    return original(argv,**kwargs)
subprocess.run=trace
before=state()
with tempfile.TemporaryDirectory(prefix='st_01a2622a-old-',dir=HERE) as tmp:
    scratch=Path(tmp)
    env=os.environ | {'TMP':tmp,'TEMP':tmp,'TMPDIR':tmp,'PYTHONDONTWRITEBYTECODE':'1','GIT_OPTIONAL_LOCKS':'0'}
    for group, label, kind, fields in [('h2','date-to-precise','dataset',{'availability_precision':CLOCK}),('h2','legacy-to-precise','dataset',{'availability_precision':CLOCK}),('h3','legacy-to-veto','source_revision',{'access':'local_only','export_content':'forbidden_copy'})]:
        key=group.upper()+'-'+label
        old=json.loads((HERE.parent/f'{group}-cli.json').read_bytes())[key+'-seed']
        root,out=scratch/label,scratch/(label+'-out')
        for path,m in old['manifests'].items():
            f=out/path; f.parent.mkdir(parents=True,exist_ok=True)
            data=(json.dumps(m,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
            assert sha(data)==old['after'][path]
            f.write_bytes(data)
        names={'source','source_revision','dataset'} if group=='h2' else {'source','source_revision','claim','evidence_assessment'}
        fixture(root,names,{kind:fields},assess_source=group=='h3')
        rid,rev=old['argv'][-3],old['argv'][-1]
        run(key,root,'packet',rid+'@'+rev,out)
        print(key,rows[key]['exit'],rows[key]['stdout'],rows[key]['before']==rows[key]['after'],flush=True)
receipt={'scratch':str(scratch),'scratch_absent_after':not scratch.exists(),'worktree_probe_equal':before==state()}
print(receipt)
(HERE/'old-cli.json').open('x',encoding='utf-8').write(json.dumps({'results':rows,'cleanup':receipt},indent=2)+'\n')
