"""Independent local identity and its distinction from aggregate utility."""
from moment import solve
from terminal import np,pd,panel,get,idx,geometry,GRID,law
from pathlib import Path
def check(ph):
    out=[]
    for row in panel(ph)[0].itertuples():
        if row.model=='LR' or row.kind=='peer' or row.main=='Keep':continue
        F,C=get(tuple(getattr(row,k) for k in idx))
        d,q,b=geometry(F,C)
        des,eta,*_=GRID[int(row.main[1:])]
        w,rho=law(b,q,des)
        pi=w/w.sum()
        u=w/eta+rho*q
        r=C**2
        r/=r.sum(1,keepdims=True)
        best=solve(d,r,b,u)[0]
        def score(p,v):
            return (p[:,None]*r*np.log((v[:,None]+d)/(p[:,None]*sum(v)))).sum()
        for s in [.15,.35,.6]:
            v=(1-s)*u+s*best
            ratio=np.exp((r*np.log((v[:,None]+d)/(u[:,None]+d))).sum(1))
            z=pi*ratio
            z/=z.sum()
            p=.05*pi+.95*z
            lhs=score(p,v)-score(pi,v)-score(p,u)+score(pi,u)
            rhs=.95*((z-pi)*np.log(z/pi)).sum()
            assert abs(lhs-rhs)<1e-11 and lhs>=-1e-12
            out.append([ph,row.task,row.model,row.split,s,lhs,rhs,abs(rhs-lhs)])
    return out
if __name__=='__main__':
    a=pd.DataFrame([r for ph in ['legacy','new','extra','validation'] for r in check(ph)],
        columns=['panel','task','model','split','s','interaction','jeffreys_scaled','error'])
    a.groupby(['panel','task','s']).agg(cells=('error','size'),mean=('interaction','mean'),
        minimum=('interaction','min'),error=('error','max')).to_csv(Path(__file__).with_name('interaction.csv'))
    print('local identity',len(a),'max error',a.error.max(),'min',a.interaction.min())
