from evaluate import *
from moment import solve
import ctypes as ct
from pathlib import Path
ARR=np.ctypeslib.ndpointer(dtype='d',flags='C_CONTIGUOUS')
engine=ct.CDLL(str(Path(__file__).with_name('kernel.so'))).audit
engine.argtypes=[ct.c_int,ct.c_int,ARR,ARR,ARR,ARR,np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')]
engine.restype=ct.c_int
# sampling mixture, offset mixture, prefix feedback, depletion, number of unmodified draws
ARMS1={'Tail2':(.6,0,0,0,22),'Draw':(.6,0,0,0,0),'Bet':(0,.6,0,0,0),
       'Joint':(.6,.6,0,0,0),'Live':(.6,.6,1,0,0),'Drain':(.6,.6,1,1.,0),
       'Mild':(.25,.25,1,1.,0),'Late':(.6,.6,1,1.,16),'Joint90':(.9,.9,0,0,0)}
def inputs(F,C,w,mu,eta,rho,bet):
    delta,q,b=geometry(F,C)
    u0=w/eta+rho*q
    x=[]
    for prior in [C,.75*C+.25*F]:
        u,g,g0,_=solve(delta,prior,b,u0)
        x.extend([u,g if bet else g0])
    return np.array([q,w,u0,*x,mu])
def simulate(d,a,clock,params,T):
    y=np.zeros((len(clock),8))
    h=np.full((len(y),T),-1,np.int32)
    rc=engine(len(y),T,np.vstack([d,a]),clock,np.array(params,dtype=float),y,h)
    assert rc==0 and np.isfinite(y).all(),rc
    return y,h
def unit1(args):
    ph,i=args
    R,T=256,24
    offset=131313 if ph=='extra' else 120120
    row,data,clock=prep(ph,i,'main',R,offset)
    job=tuple(row[k] for k in idx)
    if data is not None:
        (d,q,w,_,mu,_),(eta,rho,low,fr,cut)=data
        F,C=get(job)
        arrays={b:inputs(F,C,w,mu,eta,rho,b) for b in [True,False]}
    ans=[]
    start=time.monotonic()
    for name,params in ARMS1.items():
        if data is None:
            z=np.zeros((R,8))
            h=np.full((R,T),-1,np.int32)
        else:
            z,h=simulate(d,arrays[bool(params[1])],clock,[low,fr,cut,*params],T)
        t,g,rel,bad,harm,kl0,*_=z.mean(0)
        digest=hashlib.sha256(h.astype('<i2').tobytes()).hexdigest()
        ans.append([ph,*job,T,offset,R,row.main,digest,name,t,g,rel,bad,harm,kl0,t*.03/N,g-t*.03/N,
                    (z[:,1]-z[:,0]*.03/N).std(ddof=1)/np.sqrt(R),time.monotonic()-start])
    return ans
if __name__=='__main__':
    tasks=[(ph,i) for ph in sys.argv[1].split(',') for i in range(len(panel(ph)[0]))]
    with ProcessPoolExecutor(7) as pp:rows=[r for v in pp.map(unit1,tasks,chunksize=3) for r in v]
    pd.DataFrame(rows,columns=['panel',*idx,'budget','offset','paths','gate','history_hash','arm','T',
        'gain','release','bad','harm','kl','cost','net','mcse','elapsed']).to_csv(sys.argv[2]+'.csv.gz',index=False)
