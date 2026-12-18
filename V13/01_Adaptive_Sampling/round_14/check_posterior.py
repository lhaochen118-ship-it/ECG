"""Independent NumPy prefix oracle. Reads the selected label after the race."""
from policy import *
def verify():
    err=0;count=0;bursts=0;rn=np.random.default_rng(4404)
    for ph in ['cal','random','extra']:
        for i in range(0,len(panel(ph)[0]),37):
            row,data,clock=prep(ph,i,'main',3,14371)
            if data is None:continue
            F,C,y,_=get(tuple(row[k] for k in idx),True)
            (d,q,w,pred,mu,_),(eta,rho,low,fr,cut)=data
            q,u0,arms,logratio=design(F,C,w,eta,rho,low,forecasts(ph)[str(i)],pred)
            for key,((u,s),(v,t),live) in choose_design(arms,'Strong',u0).items():
                ratios=logratio[np.arange(128),y]
                z,h=trial(d,[q,w,u0,u,s,v,t,mu,ratios],clock,[low,fr,cut,.95,1,live,0,0])
                for rr,cl in enumerate(clock):
                    alive=np.arange(128);res=cl.copy()
                    ds=[];num=[];base=[];lr=0.;step=coin=0.
                    for j in range(24):
                        a=1 if live<0 else 1/(1+np.exp(-np.clip(live*lr,-30,30)))
                        U=v+a*(u-v)
                        rate=w[alive]*np.exp((a*s+(1-a)*t)[alive])
                        pi=w[alive]/sum(w[alive]);p=.05*pi+.95*rate/sum(rate)
                        pos=(res[alive]/p).argmin()
                        ix=alive[pos]
                        assert ix==h[rr,j]
                        res[alive]-=p*(res[ix]/p[pos])
                        # Sensitivity of the log interaction on the active set.
                        noise=rn.uniform(-.05,.05,len(pi))
                        assert abs((p-pi)@noise)<=.05*abs(p-pi).sum()+1e-13
                        bursts+=1
                        lr+=logratio[ix,y[ix]]
                        num.append((U[ix]+d[ix])/p[pos]);ds.append(d[ix]);base.append(U[alive].sum())
                        alive=np.delete(alive,pos)
                        if j+1 not in (4,8,12,16,24):continue
                        A=np.array(base)+np.cumsum(ds[::-1])[::-1]
                        L=sum(1/A);Q=q[alive].sum()
                        margin=sum(np.log(num/A))+(1-low)*L*Q-max(np.log(100.),-1-np.log(.0064*L))-1e-10
                        if margin>=0 or j==23:
                            step=min(1.,low+max(0.,margin)/max(1e-200,L*Q)) if Q else 1.
                            coin=np.exp(min(0.,margin));break
                        if j+1>=fr and np.mean(ds/w[h[rr,:j+1]])<=cut:break
                    e=np.eye(F.shape[1])[y[alive]]
                    g=(((F[alive]-e)**2).sum()-((F[alive]+step*(C[alive]-F[alive])-e)**2).sum())/256
                    vals=[j+1,coin*g,coin,coin*(g<=1e-12),coin*max(0.,-g)]
                    err=max(err,abs(z[rr,:5]-vals).max());count+=1
    print('paths',count,'max error',err,'perturbations',bursts)
    assert err<1e-9 and count>300
if __name__=='__main__':verify()
