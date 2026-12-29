"""Run the recorded Markets harness with two independently worded reasons in the duplicate-field control."""
from pathlib import Path

harness = Path(__file__).resolve().with_name('markets-patch-qa.py')
source = harness.read_text(encoding='utf-8')
old = 'two = json.dumps(json.loads(unknown) * 2)'
new = '''two = json.dumps(json.loads(unknown) + ['implementation_locator|not_applicable|A second independently worded reason for the same field.'])'''
assert source.count(old) == 1
exec(compile(source.replace(old, new), str(harness), 'exec'), {'__file__': str(harness), '__name__': '__main__'})
