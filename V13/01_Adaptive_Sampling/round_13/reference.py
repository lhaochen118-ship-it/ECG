"""Independent replay with direct Brier scoring and a suffix-based certificate."""
from sequential import *
def replay(F,C,y,w,mu,eta,rho,low,fr,cut,par,clock,T=24):
    mix,bet,live,tilt,start=par
    delta,q,b=geometry(F,C)
    u0=w/eta+rho*q
    def plan(prior):
        u,g,g0,_=solve(delta,prior,b,u0)
        return u,g if bet else g0
    a,v=plan(C)
    c,h=plan(.75*C+.25*F)
    seen=[]
    dd=[]
    bs=[]
    num=[]
    L=0.
    residual=clock.copy()
    step=coin=0.
    left=np.arange(N)
    for j in range(T):
        z=np.clip((sum(dd)+.5)/(sum(q[seen])+1),0,1) if live else 1.
        f=bet if j>=start else 0.
        u=(1-f)*u0+f*(z*a+(1-z)*c)
        rate=(z*v+(1-z)*h)*np.exp(np.clip(-tilt*L*(mu+(1-low)*q),-2,2))
        p=w[left]/sum(w[left])
        if j>=start:p=p*(1-mix)+mix*rate[left]/sum(rate[left])
        times=residual[left]/p
        pos=times.argmin()
        residual[left]-=times[pos]*p
        pick=left[pos]
        bs.append(sum(u[left]))
        seen.append(pick)
        d=delta[pick,y[pick]]
        dd.append(d)
        num.append((u[pick]+d)/p[pos])
        left=np.delete(left,pos)
        A=np.array(bs)+np.cumsum(dd[::-1])[::-1]
        L=sum(1/A)
        if j+1 not in (4,8,12,16,24):continue
        margin=sum(np.log(num/A))-max(np.log(100.),-1-np.log(.0064*L))-1e-10+(1-low)*L*sum(q[left])
        if margin>=0 or j+1==T:
            coin=min(1,np.exp(margin))
            step=min(1,low+max(0.,margin)/max(1e-200,L*sum(q[left])))
            break
        if j+1>=fr and np.mean(dd/w[seen])<=cut:break
    e=np.eye(C.shape[1])[y[left]]
    gain=(((F[left]-e)**2).sum()-((F[left]+step*(C[left]-F[left])-e)**2).sum())/(2*N)
    return seen,[len(seen),coin*gain,coin,coin*(gain<=1e-12),coin*max(0,-gain)]
def verify():
    count=err=0
    for ph,i in [('new',0),('new',37),('legacy',0),('legacy',175),('legacy',412),('extra',403),('extra',840)]:
        row,data,clock=prep(ph,i,'main',12,1733)
        if data is None:continue
        (d,q,w,_,mu,_),(eta,rho,low,fr,cut)=data
        F,C,y,_=get(tuple(row[k] for k in idx),True)
        for params in ARMS1.values():
            out,h=simulate(d,inputs(F,C,w,mu,eta,rho,params[1]),clock,[low,fr,cut,*params],24)
            for j,c in enumerate(clock):
                seen,v=replay(F,C,y,w,mu,eta,rho,low,fr,cut,params,c)
                assert list(h[j,:len(seen)])==seen
                err=max(err,abs(v-out[j,:5]).max())
                count+=1
    assert count>100 and err<1e-9
    print('independent paths',count,'max absolute error',err)
if __name__=='__main__':verify()
