"""Replay exact Update File sections using the native patch parser on Windows."""
from collections import Counter
from importlib import import_module
import subprocess

qa = import_module('verify-source-returns')
run_native = subprocess.run


def run_sections(args, **kwargs):
    executable, option, payload = args
    start = '*** Begin Patch\n'
    end = '*** End Patch\n'
    marker = '*** Update File: '
    assert payload.startswith(start + marker) and payload.endswith(end)
    parts = payload.removeprefix(start).removesuffix(end).split(marker)
    assert len(parts) == 44 and parts.pop(0) == ''
    batches = [start + marker + part + end for part in parts]
    assert start + ''.join(p.removeprefix(start).removesuffix(end) for p in batches) + end == payload
    out = []
    errors = []
    for patch in batches:
        result = run_native([executable, option, patch], **kwargs)
        out.append(result.stdout)
        errors.append(result.stderr)
        if result.returncode:
            break
    print(f'NATIVE SECTION REPLAY: {len(out)} of {len(batches)} sections invoked; last exit={result.returncode}')
    return subprocess.CompletedProcess(args[:2], result.returncode, ''.join(out), ''.join(errors))


if __name__ == '__main__':
    qa.subprocess.run = run_sections
    qa.main()
