"""Public tilts and Monte Carlo runner. Apply the prior round's bet unchanged."""
from policy import *
from retry import retry_inputs
from sequential import simulate
from time import perf_counter
D=Path(__file__).parent
adjust=ct.CDLL(str(D/'corrected.so')).audit
adjust.argtypes=engine.argtypes
adjust.restype=ct.c_int
GRID=['Light','Price','Retain','Fade','Evidence','Balance','Drain','Carry','Cost','Reserve']
def scores(name,q,w,mu,low,s,t,pred):
    f=.03/(.03+q.mean())
    v=np.clip(mu/w,-1,1)
    r=np.clip((mu+(1-low)*q)/w.mean(),-2,2)
    # mix of expected evidence, anticipated forgone payoff, and early stopping.
    a,b,c,e={
        'Light':(.5,0,0,0),'Price':(1,-1.5*f*f,0,0),
        'Retain':(.6,0,-.12,0),'Fade':(1-f,-1.5*f*f,0,0),
        'Evidence':(1,0,0,.5),'Balance':(1,-.75*f*f,-.08,0),
        'Drain':(.5,-.8*f,-.08,0),'Carry':(.75,-.5*f*f,0,.25),
        'Cost':(1,-2.5*f**3,0,0),'Reserve':(.7,0,-.25*f,0),
        'SFBet':(0,0,0,0),'SF':(1,0,0,0)
    }[name]
    extra=b*v+c*r+e*pred
    return a*s+extra,a*t+extra
def unit(arg):
    ph,k,names=arg
    R,off=(512,15003) if ph=='hold' else (512,15004) if ph=='freshom' else settings(ph)
    row,data,clock=prep(ph,k,'main',R,off)
    job=tuple(row[c] for c in idx)
    tree=row.kind=='up' and row.model!='LR'
    if data is not None:
        F,C,y,seed=get(job,True)
        (d,q,w,pred,mu,_),(eta,rho,low,fr,cut)=data
        q,u0,arms,logratio=design(F,C,w,eta,rho,low,forecasts(ph)[str(k)],pred)
        (u,s),(v,t),live=arms['Strong']
        if not tree:live=0.
        ratios=logratio[np.arange(128),y]
    else:seed=get(job,True)[3]
    out=[]
    for tag in names:
        if tag=='SF' and ph=='cal' and tree:continue # cached Strong
        if tag=='SFBet' and ph=='random' and tree:continue # cached BetOnly
        since=perf_counter()
        if data is None:
            z=np.zeros((R,8));h=np.full((R,24),-1,np.int32)
        elif tag=='Hybrid':
            if tree:
                x=retry_inputs(F,C,w,mu,eta,rho,2)
                par=[low,fr,cut,.6,.6,0.,0.,0.]
            else:
                x=np.array([q,w,u0,u0,w*np.exp(pred),u0,w,mu])
                par=[low,fr,cut,.25,0.,0.,1.,0.]
            z,h=simulate(d,x,clock,par,24)
        else:
            name=tag.removesuffix('_IPW').removesuffix('_CV')
            if name=='UniformCoin':a,b,U,V=u0*0,u0*0,u0,u0
            elif name in ('RMS','Residual'):
                prob=forecasts(ph)[str(k)]
                delta=geometry(F,C)[0]
                center=(u+v)/2 if name=='RMS' else -(prob*delta).sum(1)
                sigma=np.sqrt(((delta+center[:,None])**2*prob).sum(1))
                a=b=np.log(np.maximum(sigma,1e-14)/w)
                U,V=u,v
            else:
                a,b=scores(name,q,w,mu,low,s,t,pred)
                U,V=u,v
            x=[q,w,u0,U,a,V,b,mu,ratios]
            par=[low,fr,cut,.95,1.,live,0.,0.]
            if tag.endswith(('_IPW','_CV')):
                par[6]=float(tag.endswith('_CV'))
                z=np.zeros((R,8));h=np.full((R,24),-1,np.int32)
                assert adjust(R,24,np.vstack([d,x]),clock,np.asarray(par,float),z,h)==0
            else:z,h=trial(d,x,clock,par)
        elapsed=perf_counter()-since
        assert np.isfinite(z).all()
        if not out:origin=h
        union=((origin>=0)|(h>=0)).sum()
        overlap=((h==origin)&(h>=0)).sum()/union if union else np.nan
        T,g,rel,bad,harm,kl,*_=z.mean(0)
        net=z[:,1]-z[:,0]*.03/128
        if not out:base=net
        out.append([ph,*job,row.main,R,off,int(seed),tag,T,g,rel,bad,harm,kl,T*.03/128,net.mean(),
             hashlib.sha256(h.astype('<i2').tobytes()).hexdigest(),overlap,(net-base).std(ddof=1)/np.sqrt(R),
             q.mean() if data is not None else np.nan,elapsed])
    return out
def run(ph,names,file):
    assert not Path(file).exists()
    with ProcessPoolExecutor(7) as pp:
        rows=[r for x in pp.map(unit,[(ph,i,names) for i in range(len(panel(ph)[0]))],chunksize=3) for r in x]
    df=pd.DataFrame(rows,columns=['panel',*idx,'gate','reps','offset','seed','arm','T','gain','release','bad','harm','kl','cost','net','hash','overlap','paired_mcse','q','seconds'])
    df.to_csv(file,index=False)
    print(ph,len(df))
if __name__=='__main__':run(sys.argv[1],sys.argv[3:],sys.argv[2])
