"""Refresh descriptive groups on the attributed grid. No policy search."""
from reduce07 import (np, json, LO, HI, DAYS, states, probes, groups, exposure,
                      digest, sha, dump, table, plan, Path, PLAN)
from replay_reconciled07 import ReconciledReplay07, OUT, pd
from symbolic07 import partition
from witness07 import check_cell

ROOT = OUT / 'dependence'


def review(r):
    b = r.tape.bars
    i = np.flatnonzero(r.eligible)
    assert (i >= 14).all() and (b[:, 14] >= LO).all() and (b[:, 16] <= HI).all()
    assert (b[1:, 14] >= b[:-1, 16]).all()
    w = b[i[:, None] + np.arange(-14, -1)]
    assert np.all(w[:, -1, 16] <= b[i, 14])
    ranges = (w[:, :, 4] - w[:, :, 5]) / w[:, :, 3]
    volatile = ranges[:, -3:].mean(1) > 1.5 * ranges[:, :-3].mean(1)
    closes = w[:, -7:, 6]
    moves = np.diff(np.log(closes), axis=1)
    efficiency = abs(moves.sum(1)) / np.maximum(abs(moves).sum(1), 1e-12)
    regime = np.where(volatile, 1, np.where(efficiency >= .6, 2, 3))
    np.testing.assert_array_equal(regime, r.tape.regimes[i])
    changes = np.diff(closes, axis=1)
    code = np.ravel_multi_index((regime-1, (changes[:, -1] > 0).astype(int),
                                 (changes[:, :-1] > 0).sum(1)), (3, 2, 6))
    st = states(b, r.eligible, r.tape.regimes)
    np.testing.assert_array_equal(st[i], np.where(changes[:, -1] == 0, 0, code+1))
    assert (st[~r.eligible] == -1).all()
    return st


def daily(ends, marks, capital):
    days = (ends.astype('i8') - 1 - LO) // 86400
    last = np.searchsorted(days, np.arange(DAYS), side='right')
    levels = np.r_[capital, marks][last]
    return levels / np.r_[capital, levels[:-1]] - 1


def refresh(key, r, st, policies, ledger):
    pending = {row.rule: row for row in ledger.itertuples()}
    paths, masks, returns = {}, {}, {}
    x = r.values
    for name, valid, sig in probes(x[:, :366], x[:, 366:], r.eligible, st, policies):
        if name not in pending:
            continue
        row = pending.pop(name)
        out, tr = r.engine.execute(sig, True)
        identity, mask = exposure(tr, sig)
        assert valid.any() and digest(identity) == row.path_sha
        assert mask[2] == out['trades'] == row.trades and not out['exit_size_failures']
        assert out['suspect_trades'] == row.suspect == row.suspect_trades
        y = daily(r.tape.bars[:, 16], tr[:, 6], r.engine.limits.capital)
        assert abs(np.prod(1+y) - 1 - row.net) < 1e-10
        paths[name] = dict(key=key, rule=name, path_sha=row.path_sha, category=row.category,
                           trades=mask[2], days=int(np.count_nonzero(y)),
                           behaviour='', dependency='', anchor_corr='', joint='')
        masks[name], returns[name] = mask, y
    assert not pending and list(paths) == ledger.rule.tolist()
    stats = groups(paths, masks, returns)
    matrix = np.stack(list(returns.values())) if returns else np.empty((0, DAYS))
    np.save(ROOT / (key+'.npy'), matrix, allow_pickle=False)
    return list(paths.values()), stats


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    source = OUT / 'attribution.json'
    audit = json.loads(source.read_text())
    for file, expected in audit['hashes'].items():
        assert sha(OUT/file) == expected
    ledger = pd.read_csv(OUT/'replayed.csv').merge(
        pd.read_csv(OUT/'path_causes.csv'), on=['key','rule','path_sha'], validate='1:1')
    assert len(ledger) == 10098 and ledger.category.value_counts().to_dict() == audit['paths']
    assert not ledger.duplicated(['key','path_sha']).any()
    ROOT.mkdir(exist_ok=True)
    spec, policies = plan()
    rows, counts, hist, found = [], [], [], {}
    fx = {}
    for key, symbol, frame in spec['cells']:
        r = ReconciledReplay07(key)
        st = review(r)
        np.save(ROOT / (key+'_states.npy'), st, allow_pickle=False)
        freq = np.bincount(st[r.eligible], minlength=37)
        hist.append(dict(key=key, **{str(j): int(n) for j,n in enumerate(freq)}))
        if symbol.endswith('USDT') and frame in ('30m','1h','4h','1d') and len(found)<35:
            check_cell(key, found, t=r.tape, state=st)
        assert bool(r.tape.terms[0,9]) == (symbol != 'EURUSD')
        if symbol == 'EURUSD':
            if frame == '1d':
                classes, histories, calls = partition(r.engine, st)
                assert len(classes) == calls == 4096 and all(not c['short'] for c in classes)
                fx = dict(classes=calls, histories=histories)
            else:
                for side in (-1, 1):
                    assert not r.engine.execute(np.full(len(st), side, dtype='i1'), True)[0]['trades']
        cell, stats = refresh(key, r, st, policies, ledger[ledger.key==key])
        rows.extend(cell)
        counts.append(dict(key=key, eligible=int(freq.sum()), reachable=int((freq>0).sum()), **stats))
        print(key, stats['active'], stats['dependency'], flush=True)
    totals = {k:sum(c[k] for c in counts) for k in counts[0]
              if k not in ('key','reachable','participation_ratio')}
    reached = {i for i in range(37) if any(h[str(i)] for h in hist)}
    assert reached == set(found) == set(range(37)) - {25,36} and fx
    assert totals['eligible']==190360 and totals['active']==len(ledger)
    for name, data in [('groups',rows), ('counts',counts), ('states',hist)]:
        table(ROOT/(name+'.csv'), data)
    dump(ROOT/'report.json', dict(totals=totals, fx=fx, histories=2**len(found),
         attribution=sha(source), script=sha(Path(__file__)), policy_sha=spec['policy_sha'],
         method={k:PLAN[k] for k in ('behaviour','dependence','representative_order','scope')},
         hashes={p.name:sha(p) for p in ROOT.iterdir() if p.suffix in ('.csv','.npy')}))
    print(totals, fx)


if __name__ == '__main__':
    main()
