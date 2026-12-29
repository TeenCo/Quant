from preflight import *
from difflib import SequenceMatcher
portfolio = '[[Mathematics/Portfolio construction]]'
anchor = '[[Portfolio construction and estimation risk]]'
candidate = [v.replace('[[Machine learning/', '[[Machine Learning/') for v in current]
candidate.insert(candidate.index(anchor)+1, portfolio)
assert Counter(candidate) == Counter(new)
assert [v for v in candidate if v != portfolio] == [v for v in new if v != portfolio]
print(json.dumps(dict(sequence_differences=[(op, i, j, k, l, candidate[i:j], new[k:l]) for op,i,j,k,l in SequenceMatcher(a=candidate,b=new,autojunk=False).get_opcodes() if op!='equal'], placement={name: tokens[tokens.index(portfolio)-1:tokens.index(portfolio)+2] for name,tokens in [('live_index',product),('candidate',candidate),('historical',new)]}), ensure_ascii=True, indent=2))
