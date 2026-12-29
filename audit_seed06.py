"""Independent checks for Round 6 retained traces and private execution flags."""
from decimal import Decimal
import json
import numpy as np
import pandas as pd
from audit_screen_orders import reference, SWITCH
from seed06 import OUT, GRID, MODES, RULES, LO, HI, Engine, Tape, hashfile, table, summarize
from schedule_bank import ScheduleBank, recover

def audit():
    fix=OUT/'reporting_fix.json'
    if fix.exists():
        assert hashfile(OUT/'ledger.csv')==json.loads(fix.read_text())['original_ledger']
    ledger=pd.read_csv(OUT/'ledger.csv',float_precision='round_trip')
    assert len(ledger)==23*len(RULES)*len(MODES)
    assert not ledger.duplicated(['cell','mode','rule']).any()
    assert not ledger.loc[ledger.rule==0,'trades'].any()
    primary=ledger[ledger['mode']=='neural']
    mask=((primary.trades>=30)&(primary[['block1','block2','block3']].gt(0).sum(axis=1)>=2)&(primary.drop_best>0))
    assert np.array_equal(mask,primary.passed)
    assert np.array_equal(mask&~primary.duplicated(['cell','path_hash']),primary.retained)
    kept=primary[primary.retained==1]
    pd.testing.assert_frame_equal(kept.reset_index(drop=True),pd.read_csv(OUT/'retained.csv',float_precision='round_trip'))
    checks=[]
    refs={}
    for key,group in kept.groupby('cell',sort=False):
        _,s,f=key.split('_')
        if s.endswith('USDT') and s not in refs:
            vwap,low=reference(s)
            refs[s]=(vwap.to_numpy(),low.to_numpy(),int(low.index[0]))
        target=OUT/key/'neural'
        tape=Tape.load(GRID/key)
        engine=Engine(tape)
        bank=np.memmap(target/'bank.i8',mode='r',dtype='i1',shape=(len(RULES),len(tape.bars)))
        recover(GRID/key,target,int(group.rule.iloc[0]))
        diverse=[]
        for r in group.itertuples():
            sig=bank[r.rule]
            out,tr=engine.execute(sig,True)
            for name,value in out.items():
                recorded=getattr(r,name)
                assert value==recorded or (np.isnan(value) and np.isnan(recorded))
            different=len(diverse)<32 and all(np.mean(sig!=x)>=.12 for x in diverse)
            assert different==r.diverse
            if different:diverse.append(sig)
            pnl=[]
            block=[0.,0.,0.]
            flags=0
            uncertain=0
            fees=ticks=0.
            for j in np.flatnonzero(tr[:,3]):
                i=int(tr[j,7])
                a,b=int(tape.bars[i,14]),int(tape.bars[j,16])
                q,entry=tr[i,1:3]
                exit_price=tr[j,4]
                side=int(sig[i])
                assert LO<=a<b<=HI and q>0
                fee=q*tape.terms[0,1]*(entry+exit_price)
                fees+=fee
                ticks+=q*2*tape.terms[0,0]
                net=side*q*(exit_price-entry)-fee
                assert abs(net-tr[j,5])<1e-8
                block[(b-1-LO)*3//(HI-LO)]+=net
                pnl.append(net)
                suspect=bool(tape.bars[i:j+1,2].any())
                flags+=suspect
                if s in refs:
                    vwap,low,base=refs[s]
                    u,v=(a-base)//60,(b-base)//60
                    assert 5<=u<v<=len(low)
                    step=Decimal('0.00001' if s=='BTCUSDT' else '0.0001')
                    assert side==1 and Decimal(str(q))%(step if a>=SWITCH else step/10)==0
                    assert q*entry>=10
                    floor=low[u-5:v].min()
                    uncertain+=int(suspect or not np.isfinite(vwap[u]+floor) or q*min(vwap[u],floor)<10
                                   or Decimal(str(q))%(step if b-1>=SWITCH else step/10)!=0)
                elif s=='AAPL':
                    assert side==1 and q%1==0
                else:
                    assert s=='EURUSD' and q%1000==0
            np.testing.assert_allclose(block,[r.block1,r.block2,r.block3],atol=1e-8,rtol=0)
            np.testing.assert_allclose([fees,ticks,sum(pnl)-max(pnl)],[r.fees,r.tick_cost,r.drop_best],atol=1e-8,rtol=0)
            assert len(pnl)==r.trades and flags==r.suspect_trades
            checks.append(dict(cell=key,rule=r.rule,diverse=r.diverse,trades=len(pnl),suspect=flags,
                               uncertain_crypto=uncertain,exit_errors=int(r.exit_size_failures),
                               review=int(flags+uncertain+r.exit_size_failures>0)))
    table(OUT/'execution.csv',checks)
    check=pd.DataFrame(checks)
    review=kept.merge(check,on=['cell','rule','diverse','trades'],validate='one_to_one')
    assert len(review)==len(kept)
    review.to_csv(OUT/'review.csv',index=False)
    print(check.groupby('cell',sort=False).agg({'rule':'count','diverse':'sum','review':'sum','suspect':'sum','uncertain_crypto':'sum','exit_errors':'sum'}))
    print(check.sum(numeric_only=True))
    print('distinct ID count',kept.rule.nunique(),'passes',primary.passed.sum(),'distinct paths',primary.groupby('cell').path_hash.nunique().sum())
    print('unflagged diverse',len(check[(check.review==0)&(check.diverse==1)]))
    print('active neural',summarize(primary[primary.trades>0].to_dict('records'),'active'))
    print('active distinct',summarize(primary[(primary.trades>0)&(primary.path_id==primary.rule)].to_dict('records'),'distinct'))
    print('unique retained',summarize(kept.to_dict('records'),'retained'))
    print('matched ledger',hashfile(OUT/'ledger.csv'))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Checks required')
    audit()
