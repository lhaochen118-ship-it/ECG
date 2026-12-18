from experiment import plan,fields,cols,save,fetch,ProcessPoolExecutor,Path
from external import readpool
from audit import score
from engine import *
from solve import solve,evaluate
from decision import GRID
from improve import updates
from geometry import clusters
from types import SimpleNamespace
import pandas as pd
from summary import boot,cluster
import json

def inputs(r):
    if r.panel=='external':
        return readpool(r.task,r.kind,r.split)
    return fetch(r.task,r.kind,r.split)

def tight(pub):
    V,o,q,w,rho,et=pub
    b=np.maximum(1e-12,-V.min(-1)-o)
    return np.maximum((b-q).max(1),.05*b.max(1))

def one(job):
    r=SimpleNamespace(**job)
    FF,CC,yy,s=inputs(r)
    F,C,y=FF[r.inc,:128],CC[:100,:128],yy[:128]
    M=C.mean(0)
    fam=np.r_[np.arange(3),3+(np.arange(97)%5)]
    def pool(A):return np.stack([A[fam==j].mean(0) for j in range(8)])
    grouped=pool(C)
    shuffled=pool(C[np.r_[np.arange(3),np.random.default_rng(14201).permutation(97)+3]])
    full,_=public(F,C,r.key,'anchor')
    p,_=prepare(F,M,grouped,r.key)
    w,g=full[3],p[3]
    law=GRID[r.key][0]
    if law=='center':
        assert np.all(tight(p)<=tight(full)+1e-12)
        w0=public(F,C,r.key,'mean')[0][3]
        alt=np.maximum(w0,.5*tight(p))
        assert np.all(alt<=g+1e-12)
    else:
        assert np.all(g<=w+1e-12)
        alt=g
    choices=[('FullOnFamily',C,g),('ShuffleFixed',shuffled,g),('ShuffleAudit',shuffled,None),('MeanFixed',M[None],g)]
    if not np.array_equal(g,alt) and r.pricePred>0:
        choices.append(('TightCenter',grouped,alt))
    gate=int(r.pricePred>0)
    clk=np.random.default_rng(s+8391).exponential(size=(r.draws,128))
    rows=[]
    ref=indices(clk,g)
    tv=abs(g/g.sum()-w/w.sum()).sum()/2
    meta=[*[job[k] for k in fields],law,gate,g.sum()/w.sum(),tv,alt.sum()/g.sum()]
    for name,v,fixed in choices:
        pub,pi=prepare(F,M,v,r.key,fixed)
        if name=='MeanFixed':
            V,o,q,wt,rho,et=pub
            pub=(V[:,:1],o[:,:1],q[:,:1],wt,rho,et[:,:,:1])
            pi=np.ones(1)
        I=indices(clk,pub[3])
        if gate:
            Y=query_prefix(I,lambda j,i:y[i],F.shape[1])
            out=decide(pub,pi,I,Y)
            G,live,_=score(F,y,pub,pi,I,out)
            _,h,L,gap,pm,sm=out
        else:G=live=h=L=gap=np.zeros(len(I))
        for j,val in enumerate(G):
            rows.append([*meta[:7],j,name,s+8391,gate,gate*24,keyhash(I[j] if gate else []),
                        keyhash(ref[j] if gate else []),int(live[j]),val,gate*.005625,val-gate*.005625,
                        int(live[j] and val<=1e-12),max(-val,0),L[j],gap[j]])
    return rows,meta

def inspect(plan,old,get_state=False):
    r=old.loc[old.gap.idxmax()]
    assert r.arm=='ShrinkAuditMax'
    v=plan[(plan[fields]==r[fields]).all(axis=1)].iloc[0]
    FF,CC,y,s=inputs(v)
    F,C=FF[v.inc,:128],CC[:100,:128]
    bank=clusters(F,C,s)[0]
    u=dict((name,z) for name,z,_ in updates(F,C,bank))[r.arm]
    pub,pi=prepare(F,C.mean(0),u,v.key)
    I=indices(np.random.default_rng(s+8391).exponential(size=(32,128)),pub[3])[[int(r.path)]]
    assert keyhash(I[0])==r.idx
    S=prefix(pub,I,y[I],pi)
    if get_state:return S
    xx,h,gap=solve(S,1500)
    X=expand(xx,S)
    L=evaluate(S,X)
    X*=((h>TOL)&(L>=0))[:,None]
    G,*_=score(F,y[:128],pub,pi,I,(X,h/128,L/128,gap/128,0,0))
    return dict(task=r.task,path=r.idx,old_gap=r.gap,new_gap=gap.item()/128,old_net=r.net,new_net=G.item()-.005625)

def jobs():
    a=plan().query('K==100 and side=="top"').assign(draws=8)
    return pd.concat([a,pd.read_csv('external_plan.csv')],ignore_index=True)

def analyze(df,old):
    keys=fields+['path']
    ck=old.query('arm=="FamilyAuditMax"')[keys+['idx']]
    check=df.merge(ck,on=keys,validate='many_to_one')
    assert (check.idx_y==check.family_idx).all() and len(check)==len(df)
    fixed=check.query('arm in ["FullOnFamily","ShuffleFixed","MeanFixed"]')
    assert (fixed.idx_x==fixed.idx_y).all()
    t=df.groupby(['panel','task','arm']).net.mean().unstack()
    d=pd.read_csv('by_task.csv').query('side=="top" and K==100').pivot(index=['panel','task'],columns='arm',values='net')
    a=d.join(t)
    if 'TightCenter' in df.arm.values:
        ids=keys+['arm','net']
        tt=pd.concat([df.query('arm=="TightCenter"')[ids],old.query('arm=="FamilyAuditMax"')[ids]]).drop_duplicates(keys)
        a['TightCenter']=tt.groupby(['panel','task']).net.mean()
    a['compression']=.5*(a.FamilyMax-a.AnchorMax+a.FamilyAuditMax-a.FullOnFamily)
    a['design']=.5*(a.FullOnFamily-a.AnchorMax+a.FamilyAuditMax-a.FamilyMax)
    a['interaction']=a.FamilyAuditMax-a.FamilyMax-a.FullOnFamily+a.AnchorMax
    a['closed']=0.
    assert abs(a.compression+a.design-(a.FamilyAuditMax-a.AnchorMax)).max()<1e-12
    save(a.reset_index(),'factorial_tasks.csv')
    rows=[]
    for panel,x in a.groupby(level=0):
        for k in ['FullOnFamily','ShuffleFixed','ShuffleAudit','MeanFixed','FamilyMax','AnchorMax','MeanMax','TightCenter','BaseAuditMax','compression','design','interaction']:
            if k not in x:continue
            left,right=('FamilyAuditMax',k) if k not in ('design','compression','interaction') else (k,'closed')
            s=x[left]-x[right]
            w,l=(s>1e-10).sum(),(s< -1e-10).sum()
            rows.append([panel,left,right,s.mean(),*boot(s),w,len(s)-w-l,l,s.median()])
    save(pd.DataFrame(rows,columns='panel A B delta lo hi win tie loss median'.split()),'factorial_contrasts.csv')

if __name__=='__main__':
    df=jobs()
    old=pd.concat([pd.read_csv(f) for f in ['100top_paired.csv.gz','external_paired.csv.gz']],ignore_index=True)
    result=inspect(df,old)
    Path('solver_check.json').write_text(json.dumps(result,indent=2))
    with ProcessPoolExecutor(8) as pp:parts=list(pp.map(one,df.to_dict('records'),chunksize=2))
    save(pd.DataFrame([m for _,m in parts],columns=fields+'law gate mass_ratio tv tight_ratio'.split()),'envelopes.csv')
    extra=pd.DataFrame([v for a,m in parts for v in a],columns=fields+'path arm seed gate T idx family_idx release gain cost net bad harm margin gap'.split())
    save(extra,'factorial_paired.csv.gz')
    analyze(extra,old)
    print('factorial',len(extra),result)
