"""Run only the offline modules that never stage, and preserve their transcripts."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation')


def main() -> int:
    status = 0
    for module in ('test_llm_research_library', 'test_llm_packet_builder', 'test_llm_eligibility'):
        cmd = [sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'Research/Tests', '-p', module + '.py', '-v']
        with tempfile.TemporaryDirectory(prefix='eligibility-test-') as scratch:
            env = os.environ | {key: scratch for key in ('TMP', 'TEMP', 'TMPDIR')} | {'PYTHONDONTWRITEBYTECODE': '1'}
            run = subprocess.run(cmd, cwd=WORK, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace', check=False)
            count = len(list(Path(scratch).iterdir()))
        gone = not Path(scratch).exists()
        (HERE / (module + '.log')).write_text(f'argv={cmd!r}\ncwd={WORK}\nexit={run.returncode}\nscratch={scratch}\nchildren_before_cleanup={count}\nscratch_absent_after={gone}\n{run.stdout}', encoding='utf-8')
        print(module, run.returncode, gone, flush=True)
        status |= run.returncode or not gone
    return status


if __name__ == '__main__':
    raise SystemExit(main())
