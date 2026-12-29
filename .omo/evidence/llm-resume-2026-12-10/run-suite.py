import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation')
cmd = [sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'Research/Tests', '-p', sys.argv[1], '-v']
with tempfile.TemporaryDirectory(prefix='st_01a26110-suite-') as tmp:
    print('suite scratch:', tmp, flush=True)
    env = os.environ | {'TMP': tmp, 'TEMP': tmp, 'TMPDIR': tmp, 'PYTHONDONTWRITEBYTECODE': '1', 'GIT_OPTIONAL_LOCKS': '0'}
    p = subprocess.run(cmd, cwd=WORK, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    pending = sorted(str(f.relative_to(tmp)) for f in Path(tmp).iterdir())
clean = not Path(tmp).exists()
report = f'cwd={WORK}\nargv={cmd!r}\nexit={p.returncode}\nscratch={tmp}\nscratch_children_before_final_cleanup={pending!r}\nscratch_absent_after={clean}\n' + p.stdout.decode('utf-8', errors='replace').replace('\r\n', '\n')
(HERE / ('offline-' + Path(sys.argv[1]).stem + '.log')).write_text(report, encoding='utf-8', newline='\n')
print(report)
raise SystemExit(p.returncode or (not clean))
