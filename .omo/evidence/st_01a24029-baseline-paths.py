"""Read-only path manifest; stdout only. Never reads a provider blob or writes a Git index."""
import collections
import hashlib
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys

MAIN = 'C:/Users/Dell/desktop/quant'
SOURCE = 'C:/Users/Dell/Desktop/quant-wt/llm-research-library-wave3'
DEST = 'C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation'
PIN = '54c665de834d17ef08a2bfafd5c1e65f18d7a154'
ENV = dict(os.environ, GIT_OPTIONAL_LOCKS='0', GIT_NO_LAZY_FETCH='1')

def git(*args, repo=SOURCE):
    return subprocess.check_output(['git', '-C', repo, *args], env=ENV)

def records(raw):
    return raw.decode('utf-8').split('\0')[:-1]

def nul(paths):
    return b''.join(path.encode('utf-8') + b'\0' for path in sorted(paths))

def digest(paths):
    return hashlib.sha256(nul(paths)).hexdigest()

def allowed(path):
    parts = path.casefold().split('/')
    return path == '.gitignore' or (
        path.startswith('Research/')
        and not set(parts) & {'.obsidian', '.omo', '.venv', '__pycache__', '_generated', '.git'}
        and not any(re.search(r'(^|[._ -])(credentials?|secrets?|\.env)([._ -]|$)', part) for part in parts)
        and (PurePosixPath(path).suffix.lower() in {'.md', '.py'} or path in {
            'Research/Tests/fixtures/valid/chain.json',
            'Research/Data/LLM research library inventory.csv',
        })
    )

EXPECTED = {
    'base': (160, '54dc0a3826789d15b2092931d375749844bd6c5a956339d6e1a7a102dc8a28e7'),
    'omit': (15016, '4a8ec796392626e7d51005ff8003e6a3c3733faef8a7ba3f216087254624a3b3'),
    'tracked': (105, '19129e863aa29a804e32707b77c0377b6c4150b45fd812183f522f1b68d6e64d'),
    'new': (228, '09e15a5c6fbf2a9afcd4639667656383d39f04bf077d1141f04f5d946e98ae33'),
    'overlay': (333, '8a13a6250bf158585371174fb00ff9e3818fc61396d29194351cdbebb5b5be53'),
    'snapshot': (388, 'e67817af13ea21c3727841d8d4eed00db83cee62d42bba20a5fb6c103abbcdb7'),
    'untracked': (519, 'c5e8841f0a21a58d1014e326023418a7db12f8dab2800a7f51bea0f0040a086c'),
}

def require(condition, message):
    if not condition:
        raise SystemExit(message)

def manifests():
    require(git('rev-parse', 'HEAD').decode().strip() == PIN, 'candidate HEAD changed')
    flags = collections.Counter(x[0] for x in records(git('ls-files', '-v', '-z')))
    require(flags == {'H': 15176}, f'unexpected candidate index flags: {flags}')
    require(not git('ls-files', '--unmerged', '-z'), 'unmerged entries')
    require(not git('diff-index', '--cached', '--name-only', '--no-renames', '-z', PIN, '--'), 'nonempty staged delta')
    tree = {}
    for row in records(git('ls-tree', '-rz', '--full-tree', PIN)):
        metadata, path = row.split('\t', 1)
        tree[path] = metadata.split()[0]
    tracked = set(records(git('diff-files', '--name-only', '--no-renames', '-z', '--')))
    untracked = set(records(git('ls-files', '-z', '--others', '--exclude-standard')))
    require(untracked == set(records(git('ls-files', '-z', '--others'))), 'ignored paths changed')
    base = {p for p in tree if allowed(p)}
    new = {p for p in untracked if allowed(p)}
    require(tracked <= base and not new & set(tree), 'unexpected tracked/untracked scope')
    include = base | new
    require(len({p.casefold() for p in include}) == len(include), 'case-fold collision')
    require(all(tree[p] in {'100644', '100755'} for p in base), 'non-regular base entry selected')
    for path in include:
        source = Path(SOURCE, path)
        for node in [source, *source.parents]:
            info = node.lstat()
            require(not getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
                    f'reparse point: {node}')
            require(stat.S_ISREG(info.st_mode) if node == source else stat.S_ISDIR(info.st_mode),
                    f'unexpected item type: {node}')
    sets = dict(base=base, omit=set(tree)-base, tracked=tracked, new=new, overlay=tracked|new,
                snapshot=include, untracked=untracked)
    for key, paths in sets.items():
        require((len(paths), digest(paths)) == EXPECTED[key], f'{key} path set changed')
    return sets

if __name__ == '__main__':
    mode, = sys.argv[1:]
    sets = manifests()
    if mode == '--report':
        print('Git version:', git('--version').decode().strip())
        print(git('worktree', 'list', '--porcelain', repo=MAIN).decode().strip())
        print('HEAD tree:', git('rev-parse', 'HEAD^{tree}').decode().strip())
        try:
            Path(DEST).lstat()
        except FileNotFoundError:
            require(Path(DEST).parent.is_dir(), 'destination parent missing')
            print('destination absent (lstat); parent directory present:', DEST)
        else:
            raise SystemExit('destination exists (lstat)')
        print('staged=0, unmerged=0, ignored=0, tracked index flags=15176 H')
        for name, paths in sets.items():
            print(name, len(paths), digest(paths))
        print('base omissions:')
        print(dict(sorted(collections.Counter('/'.join(p.split('/')[:2]) if p.startswith('Research/') else p.split('/')[0] for p in sets['omit']).items())))
        print('untracked exclusions:')
        print(dict(sorted(collections.Counter('/'.join(p.split('/')[:2]) if '/' in p else p for p in sets['untracked']-sets['new']).items())))
        print('selected modes, case-fold keys, source regular files and ancestor directories verified')
    else:
        group, separator, fmt = mode.partition(':')
        require(group in sets and fmt in ('', 'lines'), 'use --report, a group name (NUL output), or group:lines')
        if fmt == 'lines':
            print(*sorted(sets[group]), sep='\n')
        else:
            sys.stdout.buffer.write(nul(sets[group]))
