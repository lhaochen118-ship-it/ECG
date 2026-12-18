from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json,os,time,resource
import numpy as np,pandas as pd
from engine import public,prepare,indices,query_prefix,decide,keyhash
from audit import score,oracle
from geometry import clusters,cover,order,points,project
from routes import fetch,MODELS
from scipy.spatial.distance import cdist

root=Path(os.environ['V13'])
fields=['panel','task','kind','split','side','K','inc']
def execute(r,inputs=None,retry=False):
    FF,CC,yy,seed=fetch(r.task,r.kind,r.split) if inputs is None else inputs
    sl=slice(128) if r.side=='top' else slice(128,None)
    F,C,y=FF[r.inc,sl],CC[:r.K,sl],yy[sl]
    K=len(C)
    M=C.mean(0)
    gate=int(r.pricePred>0)
    size=getattr(r,'draws',8)
    clk=np.random.default_rng(seed+8391).exponential(size=(size,128))
    full,prior=public(F,C,r.key,'anchor')
    ref=indices(clk,full[3])
    mid=indices(clk,public(F,C,r.key,'mean')[0][3])
    base=[getattr(r,k) for k in fields]+[MODELS[r.inc],r.key,seed+8391,gate]
    rows=[]
    bank,meta=clusters(F,C,seed)
    meta.update(dict(zip(fields,base)))
    meta.update(gate=gate,mean_overlap=np.mean([np.isin(a,b).mean() for a,b in zip(mid,ref)]))
    if not retry:
        variants=[(k+'Max',v,False) for k,v in bank.items()]
        variants.extend([(k,bank[v],True) for k,v in [('ReauditMax','Cover'),('BaseAuditMax','Base'),('FamilyAuditMax','Family')]])
        if K!=100 or inputs is not None:
            variants.extend([('AnchorMax',C,False),('MeanMax',M[None],True)])
    else:
        from improve import updates
        variants=updates(F,C,bank)
    for name,v,change in variants:
        t0=time.perf_counter()
        pub,pi=prepare(F,M,v,r.key,None if change else full[3])
        if name=='MeanMax':
            pub,_=public(F,C,r.key,'mean')
            pub=(*pub[:-1],np.array([[[pub[-1]]]]))
            pi=np.ones(1)
        I=indices(clk,pub[3])
        if not change:assert np.array_equal(I,ref)
        if name=='MeanMax':assert np.array_equal(I,mid)
        elapsed=(time.perf_counter()-t0)*1000
        if gate:
            allowed=[set(path) for path in I]
            def query(k,i):
                allowed[k].remove(i)
                return y[i]
            Y=query_prefix(I,query,F.shape[1])
            assert not any(allowed)
            out=decide(pub,pi,I,Y)
            X,h,L,gap,pm,sm=out
            G,live,mask=score(F,y,pub,pi,I,out)
            if name=='CoverMax':
                meta['oracle_vertex_net']=oracle(F,C,y,mask).mean()-.03*24/128
        else:
            G=live=L=h=gap=np.zeros(size)
            pm=sm=0
            meta['oracle_vertex_net']=0
        cost=gate*.03*24/128
        for j,g in enumerate(G):
            path=I[j] if gate else []
            rows.append(base+[j,name,len(pi),np.log(len(pi)-1) if len(pi)>1 else 0.,
                keyhash(path),keyhash(ref[j] if gate else []),
                np.isin(path,ref[j]).mean() if gate else np.nan,
                np.mean(path==ref[j]) if gate else np.nan,gate*24,int(live[j]),g,cost,g-cost,
                int(live[j] and g<=1e-12),max(0.,-g),h[j],L[j],gap[j],elapsed,pm,sm])
    meta['peak_worker_kib']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return rows,meta

cols=fields+'family route seed gate path arm channels logJ idx anchor_idx overlap position T release gain cost net bad harm optimum_margin margin gap design_ms prefix_ms solver_ms'.split()
def plan():
    pieces=[]
    for panel in ('results','validation'):
        df=pd.read_csv(root/panel/'plan.csv')
        pieces.append(df.assign(panel=panel).query('K in [20,50,100]'))
    return pd.concat(pieces).sort_values(['K','side'],ascending=False)

def worker(arg):
    from types import SimpleNamespace
    return execute(SimpleNamespace(**arg[0]),retry=arg[1])

def save(df,name):
    df.to_csv(name,index=False,float_format='%.13g',compression=dict(method='gzip',mtime=0) if name.endswith('gz') else None)

def grid(r):
    from types import SimpleNamespace
    r=SimpleNamespace(**r)
    FF,CC,_,_=fetch(r.task,r.kind,r.split)
    F,C=FF[r.inc,:128],CC[:100,:128]
    X=points(F,C[order(C)])
    _,s,v=np.linalg.svd(X,full_matrices=False)
    rows=[]
    for d in (1,2,4,8,16,100):
        Y=X if d==100 else X@v[:d].T
        dr=0 if d==100 else np.linalg.norm(X-Y@v[:d],axis=1).max()
        for eps in (.01,.03,.1):
            c,g,a,b=cover(X,Y,eps)
            assert b<=np.hypot(eps,2*dr)+1e-10
            rows.append([r.task,r.kind,r.split,r.inc,d,eps,len(c),b,dr,(s@s)/s[0]**2 if s[0] else 0])
    return rows

def main(retry=False):
    begin=time.time()
    jobs=plan()
    if retry:jobs=jobs.query('K==100')
    label='retry_' if retry else ''
    with ProcessPoolExecutor(max_workers=min(8,len(os.sched_getaffinity(0)))) as pool:
        for (K,side),df in jobs.groupby(['K','side'],sort=False):
            fn=label+str(K)+side
            parts=list(pool.map(worker,[(r,retry) for r in df.to_dict('records')],chunksize=2))
            save(pd.DataFrame([p for rows,m in parts for p in rows],columns=cols),fn+'_paired.csv.gz')
            save(pd.DataFrame([m for _,m in parts]),fn+'_meta.csv.gz')
            print(fn,len(df),round(time.time()-begin,2),flush=True)
        if not retry:
            jobs=jobs.query('K==100 and side=="top"')
            rows=pool.map(grid,list(jobs.to_dict('records')))
            save(pd.DataFrame([s for u in rows for s in u],columns='task kind split inc r eps J R delta stable_rank'.split()),'geometry.csv.gz')
    print('done',round(time.time()-begin,2))
if __name__=='__main__':
    import sys
    main('--retry' in sys.argv)
