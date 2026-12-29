import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const root = 'C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/Research/Data/';
const receipt = readFileSync(new URL('st_01a261c2-manual-qa.md', import.meta.url), 'utf8');
const cases = [
  ['P', 'LSE daily series acquisition pilot.md', '\r\n## 2026-12-10 — Manifest-only reconciliation', null],
  ['I', 'Exhaustive dataset inventory and transformation protocol.md', '### 2026-12-10 — LSE manifest-only status', '## Phase 1 — Capture the provider catalog'],
];
for (const [id, file, start, end] of cases) {
  const bytes = readFileSync(root + file);
  const unique = (mark) => {
    const i = bytes.indexOf(mark);
    if (i < 0 || i !== bytes.lastIndexOf(mark)) throw Error(`Missing or ambiguous marker: ${mark}`);
    return i;
  };
  const lo = unique(start), hi = end === null ? bytes.length : unique(end);
  if (hi <= lo) throw Error('Invalid span');
  const original = Buffer.concat([bytes.subarray(0, lo), bytes.subarray(hi)]);
  const hash = createHash('sha256').update(original).digest('hex');
  const [, length, expected] = receipt.match(new RegExp(`^${id} +(\\d+) bytes +([a-f0-9]{64})`, 'm'));
  const pass = original.length === Number(length) && hash === expected;
  console.log(`${id} removed [${lo},${hi}); original ${original.length} bytes ${hash}; ${pass ? 'PASS' : 'FAIL'}`);
  if (!pass) process.exitCode = 1;
}
