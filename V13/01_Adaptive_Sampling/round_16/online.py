"""Single-batch API. The only access to target labels is via ask(i)."""
from policy import geometry,plan,release,np
def decide(F,C,ask,rng,allow_stop=True,price=.03,t=15):
    if not 1<=t<128 or price<0:raise ValueError('invalid budget or fee')
    _,_,w=geometry(F,C)
    history=[];labels=[]
    def purchase(i):
        i=int(i)
        assert i not in history
        label=ask(i)
        if not isinstance(label,(int,np.integer)) or not 0<=label<F.shape[1]:raise ValueError('label')
        history.append(i);labels.append(label)
        return label
    race=rng.exponential(size=128)/w
    prefix=np.argsort(race)[:t]
    for i in prefix:purchase(i)
    rem,pi,x,v,v0,(s0,c0),(Q,A,l,m,P),_=plan(F,C,prefix[None],np.array([labels]))
    left=rem[0]
    if allow_stop and v[0,1]-price<=v0[0]:
        step,coin=s0[0],c0[0]
    else:
        residual=(race[left]-race[prefix[-1]])*w[left]
        j=int(np.argmin(residual/(pi[0]*x[0])))
        y=purchase(left[j])
        step,coin=release(x[0,j],Q[0,j],A[0,j,y],l[0,j,y],m[0,j,y])
        left=np.delete(left,j)
    mix=float(step) if rng.random()<coin else 0.
    return dict(asked=history,left=left,probabilities=(1-mix)*F[left]+mix*C[left],
                step=float(step),coin=float(coin),gap=v[0,2]/128)
