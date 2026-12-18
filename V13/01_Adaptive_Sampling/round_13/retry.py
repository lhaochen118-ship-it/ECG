"""Retain the original stake as a control. Reassess misspecified log forecasts."""
import sequential as sim
from sequential import *
def retry_inputs(F,C,w,mu,eta,rho,mode):
    delta,q,b=geometry(F,C)
    u0=w/eta+rho*q
    x=[]
    for power in [mode,1]:
        prior=C**power
        prior/=prior.sum(1)[:,None]
        u,g,g0,_=solve(delta,prior,b,u0)
        x.extend([u,g])
    return np.array([q,w,u0,*x,mu])
def run(args):
    ph,i=args
    offset=131313 if ph=='extra' else 120120
    row,data,clock=prep(ph,i,'main',256,offset)
    job=tuple(row[k] for k in idx)
    acc=[]
    for tag,f,c,live,drain,mode in variants:
        if data is None:
            z=np.zeros((256,8))
            h=np.full((256,24),-1,np.int32)
        else:
            (d,q,w,pred,mu,vol),(eta,rho,low,fr,cut)=data
            F,C=get(job)
            delta,q,b=geometry(F,C)
            u0=w/eta+rho*q
            if mode>0:
                x=retry_inputs(F,C,w,mu,eta,rho,mode)
            else:
                u=b*1.03 if mode==-1 else u0
                rate=w*np.exp(pred)
                if mode==-1:rate=u
                if mode==-2:rate=w*np.exp(-pred)
                if mode==-3:rate=w*np.exp(.5*vol)
                if mode==-4:rate=w*np.exp(np.clip(-q/b,-1.,0))
                if mode==-5:rate=w*np.exp(np.clip(q/b,0.,1.))
                x=np.array([q,w,u0,u,rate,u0,w,mu])
            z,h=simulate(d,x,clock,[low,fr,cut,f,c,live,drain,0],24)
        t,g,rel,bad,harm,kl0,*_=z.mean(0)
        digest=hashlib.sha256(h.astype('<i2').tobytes()).hexdigest()
        acc.append([ph,*job,24,offset,256,row.main,digest,tag,t,g,rel,bad,harm,kl0,t*.03/N,g-t*.03/N])
    return acc
variants=[
 ('Sharp2',.6,.6,0,0,2),('Sharp4',.6,.6,0,0,4),('Sharp8',.6,.6,0,0,8),
 ('Sharp16',.6,.6,0,0,16),('SharpLive',.6,.6,1,1,8),
 ('Floor',.6,.6,0,0,-1),('FloorBet',0,.6,0,0,-1),('FloorDraw',.6,0,0,0,-1),
 ('Prior',.25,0,0,1,0),('PriorLive',.4,0,1,1,0),('Reverse',.25,0,0,0,-2),
 ('Variance',.25,0,0,1,-3),('Preserve',.3,0,0,0,-4),('Consume',.3,0,0,0,-5)]
if __name__=='__main__':
    tasks=[(ph,i) for ph in sys.argv[1].split(',') for i in range(len(panel(ph)[0]))]
    with ProcessPoolExecutor(7) as pp:rows=[r for v in pp.map(run,tasks,chunksize=3) for r in v]
    pd.DataFrame(rows,columns=['panel',*idx,'budget','offset','paths','gate','history_hash','arm','T',
        'gain','release','bad','harm','kl','cost','net']).to_csv(sys.argv[2]+'.csv.gz',index=False)
