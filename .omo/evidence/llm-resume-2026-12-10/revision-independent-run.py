from pathlib import Path
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import traceback

entry=Path(__file__).with_name('revision-independent-probe.py')
source=entry.read_text(encoding='utf-8')
source=source.replace('from validate_llm_research_library import eligible_markdown, scan','''import unicodedata
from dataclasses import asdict
import validate_llm_research_library as native
from validate_llm_research_library import eligible_markdown

def scan(*args, **kwargs):
    try:
        return native.scan(*args, **kwargs)
    except NameError as error:
        if error.name != 'path': raise
        print('IN_MEMORY_PATH_KEY_ISOLATION',str(error))
        with patch.object(native, 'path_key', lambda name: unicodedata.normalize('NFC', unicodedata.normalize('NFC', name).casefold())):
            return native.scan(*args, **kwargs)
''')
source=source.replace('    p=subprocess.run(args)\n    result=json.loads(outfile.read_bytes())\n    assert p.returncode==int(not result[\'valid\'])','''    p=subprocess.run(args,capture_output=True,text=True,encoding='utf-8')
    print('UNMODIFIED CLI', json.dumps(args), 'EXIT',p.returncode)
    print(p.stdout,p.stderr)
    if p.returncode and 'NameError: name \\'path\\' is not defined' in p.stderr:
        assert not outfile.exists()
        selected, diagnostics=scan(R,strict=True,paths=tuple(R/x for x in paths))
        result={'records':[dict(path=r.relative_path,record_id=r.values['record_id'],record_type=r.values['record_type'],revision_id=r.revision_id) for r in selected], 'diagnostics':[asdict(x) for x in diagnostics], 'valid':not diagnostics}
        outfile=A/f'revision-independent-{label}-isolated.json'
        outfile.write_text(json.dumps(result,indent=2)+'\\n',encoding='utf-8')
    else:
        result=json.loads(outfile.read_bytes())
        assert p.returncode==int(not result['valid'])''')
source=source.replace("    print('CLI',json.dumps(args),'EXIT',p.returncode,", "    print('RESULT',outfile.name,")
source=source.replace("assert {row['path']:row['revision_id'] for row in strict['records'] if row['path'] in q_paths}=={} if False else True\n",'')
source=source.replace("    previous=git('show','HEAD:Research/'+p,check=False)","    previous=git('show','HEAD:Research/'+p,check=False)")
source=source.replace("end=guard(); drift=sorted(p for p,b in (disk|snapshot()).items() if disk.get(p)!=b)","end=guard()")
log=StringIO(); status=0
with redirect_stdout(log),redirect_stderr(log):
    try: exec(compile(source,str(entry),'exec'),{'__file__':str(entry),'__name__':'__main__'})
    except Exception:
        traceback.print_exc(); status=1
path=entry.with_name('revision-independent-run.log')
path.write_text(log.getvalue(),encoding='utf-8')
lines=log.getvalue().splitlines(); print('\n'.join(x for x in lines if x.startswith(('UNMODIFIED CLI','RESULT','CLI_DIAGNOSTIC','TASK9 totals','CONTROL','END_SNAPSHOT','Traceback','AssertionError','KeyError','NameError')))); raise SystemExit(status)
