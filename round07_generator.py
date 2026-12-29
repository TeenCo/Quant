"""Round 7 v1. Deterministic catalogue and causal schedules only."""
from reduce07 import IDS, np

SEED = 707035
OBSERVED = tuple(i for i in range(37) if i not in (25,36))
REGIMES = ('volatile','trending','ranging')


def catalogue():
    rng = np.random.Generator(np.random.PCG64(SEED))
    words = rng.choice(1 << 34, size=2048, replace=False, shuffle=True)
    mask = (1 << len(OBSERVED))-1
    for j,w in enumerate(words):
        for side,word in enumerate((int(w),int(w)^mask)):
            yield dict(rule=f'S{2*j+side:04}', family='state', word=word,
                       column='', feature='', regime='', direction='')
    for col,feature in enumerate(IDS):
        for regime in REGIMES:
            for d in (1,-1):
                yield dict(rule=f'F{col:03}{regime[0]}{"+" if d==1 else "-"}',
                           family='feature', word='', column=col, feature=feature,
                           regime=regime, direction=d)


def schedule(rule, state, eligible, regimes, values):
    """Inputs in reconciled tape order. A valid tie requests cash."""
    if not np.array_equal(state>=0,eligible):
        raise ValueError('State clock mismatch')
    if rule['family']=='state':
        lookup = np.zeros(37,dtype=np.int8)
        for j,k in enumerate(OBSERVED):
            lookup[k] = (int(rule['word'])>>j)&1
        return eligible.copy(), np.where(eligible,lookup[state],0).astype(np.int8)
    col = int(rule['column'])
    if rule['family']!='feature' or IDS[col]!=rule['feature']:
        raise ValueError('Feature catalogue mismatch')
    x = values[:,col]
    finite = np.isfinite(x)
    valid = eligible & (regimes==1+REGIMES.index(rule['regime'])) & finite & np.r_[False,finite[:-1]]
    i = np.flatnonzero(valid)
    action = np.zeros(len(x),dtype=np.int8)
    action[i] = int(rule['direction'])*((x[i]>x[i-1]).astype(np.int8)-(x[i]<x[i-1]).astype(np.int8))
    return valid,action
