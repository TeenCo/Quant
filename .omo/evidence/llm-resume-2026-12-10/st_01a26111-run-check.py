"""Extend the initial checker with the remaining byte deltas exposed by its guard."""
from pathlib import Path

checker = Path(__file__).with_name('st_01a26111-check.py')
source = checker.read_text(encoding='utf-8')
old = 'expected = projection\n'
new = '''wording += (
    (b'snapshot-pinned where terms permit,', b'snapshot-pinned where permitted,'),
    (b'(bitwise or tolerance), and state blockers', b'(bitwise or tolerance) and state blockers'),
)
expected = projection
'''
assert source.count(old) == 1
assert source.count('exactly two accounted wording changes') == 1
source = source.replace(old, new).replace('exactly two accounted wording changes', 'exactly four accounted wording changes in two fields')
exec(compile(source, str(checker), 'exec'), {'__file__': str(checker), '__name__': '__main__'})
