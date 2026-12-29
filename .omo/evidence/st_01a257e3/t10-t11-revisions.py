import sys
from pathlib import Path

ROOT = Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/Research')
sys.path.insert(0, str(ROOT / 'Tools'))
from llm_research_record_format import revision_for

CONCEPT = 'Records/Engineering/concept-2f493933-1078-42d7-963e-4741d51770bc.md'
DATASET = 'Records/Tools/dataset-1c0e462a-ce4e-405d-9e8f-37f1572cb14d.md'
METHOD = 'Records/Engineering/method-03263739-58e7-42eb-add6-83af3543779b.md'


def revisions():
    concept, dataset, method = [(ROOT / p).read_text(encoding='utf-8') for p in (CONCEPT, DATASET, METHOD)]
    old = '[[LSE daily series acquisition pilot]] is the actual note basename; the inventory rationale uses a dated link label that does not match that basename. Only its first pilot sections are used here.'
    new = 'This record was split from [[Tools/Run LSE daily series sync]]. Only the first sections of [[LSE daily series acquisition pilot]] document this collection.'
    where = '## Manifest boundary\n'
    assert dataset.count(old) == concept.count(where) == 1
    rebound = concept.replace(where, 'Split from [[Engineering/Manifests tracking security and licensing]].\n\n' + where)
    old_concept = revision_for(concept)
    new_concept = revision_for(rebound)
    assert method.count(old_concept) == 1
    for p, before, after in ((CONCEPT, concept, rebound), (DATASET, dataset, dataset.replace(old, new)), (METHOD, method, method.replace(old_concept, new_concept))):
        a, b = revision_for(before), revision_for(after)
        assert f'revision_id: "{a}"' in before and a != b
        print(p, a, '->', b)


if __name__ == '__main__':
    revisions()
