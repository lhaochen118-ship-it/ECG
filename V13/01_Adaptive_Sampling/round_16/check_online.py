from online import *
from policy import D
from pathlib import Path
import json
def check():
    n=queries=skip=0;err=0
    for file in sorted(Path('packs/test').glob('*.npz'))[::13]:
        a=np.load(file);F,C,y=a['F'],a['C'],a['label']
        _,_,w=geometry(F,C)
        seed=int(a['seed'])+162050
        clocks=np.random.default_rng(seed).exponential(size=(8,128))
        prefix=np.argsort(clocks/w,axis=1)[:,:15]
        rem,pi,x,v,stop,(s,c),(Q,A,l,m,P),_=plan(F,C,prefix,y[prefix])
        for k,clk in enumerate(clocks):
            class Replay:
                def exponential(self,size):
                    assert size==128
                    return clk.copy()
                def random(self):return .325
            got=[]
            def query(i):
                assert i not in got and len(got)<16
                got.append(i)
                return y[i]
            out=decide(F,C,query,Replay(),allow_stop=k%2==0)
            assert out['asked']==got and got[:15]==prefix[k].tolist()
            assert set(out['left'])==set(range(128))-set(got)
            left=rem[k]
            if k%2==0 and v[k,1]-.03<=stop[k]:
                assert len(got)==15
                skip+=1;step,coin=s[k],c[k]
            else:
                j=np.argmin((clk[left]-np.max(clk[prefix[k]]/w[prefix[k]])*w[left])/(pi[k]*x[k]))
                assert len(got)==16 and got[-1]==left[j]
                b=y[left[j]]
                step,coin=release(x[k,j],Q[k,j],A[k,j,b],l[k,j,b],m[k,j,b])
            err=max(err,abs(step-out['step']),abs(coin-out['coin']),abs(out['probabilities'].sum(1)-1).max())
            n+=1;queries+=len(got)
    assert err<1e-9 and skip>0 and n>=500
    return dict(paths=n,queries=queries,stopped=skip,error=float(err))
if __name__=='__main__':
    results=check()
    (D/'online_checks.json').write_text(json.dumps(results,indent=1));print(results)
