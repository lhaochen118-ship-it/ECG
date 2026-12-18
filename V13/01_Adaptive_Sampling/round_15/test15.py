"""Independent callback, path, importance, and Brier checks on unused clocks."""
from value15 import *
from online15 import plan,conditional,Plan
def check():
    err=moment=0.;tested=queries=kept=0
    for ph in ['random','openml','hold']:
        for k in range(0,len(panel(ph)[0]),29):
            row,data,cl=prep(ph,k,'main',7,15993)
            if data is None:
                assert not conditional(Plan('Keep',(),()),lambda i:1/0,cl[0])[0]
                kept+=1
                continue
            job=tuple(row[r] for r in idx)
            F,C,y,_=get(job,True)
            (d,q,w,pred,mu,_),(eta,rho,low,fr,cut)=data
            pr=forecasts(ph)[str(k)]
            p=plan(F,C,row.model,row.kind,row.main,pr,pred,mu)
            delta,w,q,lr,u,s,v,t=p.data
            _,u0,arms,_=design(F,C,w,eta,rho,low,pr,pred)
            # Separate implementation of the published design.
            (_,left),(_,right),_=arms['Strong']
            shift=.25*pred-.5*(.03/(.03+q.mean()))**2*np.clip(mu/w,-1,1)
            assert np.allclose(s,.75*left+shift) and np.allclose(t,.75*right+shift)
            pi=w/w.sum()
            for tilt in [.5*(s+t),np.log(np.maximum(1e-14,np.std(delta,axis=1))/w)]:
                prob=w*np.exp(tilt)
                prob=.05*pi+.95*prob/prob.sum()
                den=((u+v)/2+d).sum()
                assert (prob>0).all() and (pi/prob<=20+1e-11).all()
                for b in [0.,mu.sum()/w.sum()]:
                    moment=max(moment,abs(prob@(b+(d/w-b)*pi/prob)-d.sum()/w.sum()))
                moment=max(moment,abs(prob@(((u+v)/2+d)/(den*prob))-1))
            z=np.zeros((len(cl),8));h=np.full((len(cl),24),-1,np.int32)
            x=[q,w,u0,u,s,v,t,mu,lr[np.arange(128),y]]
            par=np.array([low,fr,cut,.95,1.,p.params[-1],0.,0.])
            assert adjust(len(cl),24,np.vstack([d,x]),cl,par,z,h)==0
            for j,c in enumerate(cl):
                got=[]
                def reveal(i):
                    assert i not in got and len(got)<24
                    got.append(i)
                    return y[i]
                asked,rem,step,coin=conditional(p,reveal,c)
                assert asked==got==h[j,:int(z[j,0])].tolist()
                assert set(rem)==set(range(128))-set(got)
                obs=np.eye(F.shape[1])[y[rem]]
                before=F[rem]-obs
                after=before+step*(C[rem]-F[rem])
                gain=((before**2).sum()-(after**2).sum())/256.
                err=max(err,abs(step-z[j,6]),abs(coin-z[j,2]),abs(coin*gain-z[j,1]))
                tested+=1;queries+=len(got)
    assert tested>=400 and err<1e-9 and moment<1e-10
    print(dict(paths=tested,queries=queries,kept=kept,max_error=float(err),moment_error=float(moment)))
if __name__=='__main__':check()
