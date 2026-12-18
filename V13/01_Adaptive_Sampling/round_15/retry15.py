"""Independent exploratory stage. Train an admission model on old scored batches."""
from value15 import *
from results import stats,combine
from sklearn.ensemble import ExtraTreesRegressor
from historical import compare
from prepare import features
def feat(arg):
    ph,k=arg
    row=panel(ph)[0].iloc[k]
    key=tuple(row[j] for j in idx)
    F,C=get(key)
    delta,q,b=geometry(F,C)
    v=forecasts(ph)[str(k)]
    d=(delta*v).sum(1)
    # Forecast maximum gross Brier improvement for a common interpolation.
    s=np.clip(.5+.5*d.sum()/max(q.sum(),1e-12),0,1)
    g=s*(d+(1-s)*q)
    return [ph,*key,*features(F,C,*key[1:3]),q.mean(),q.std(),b.mean(),g.mean(),g.std(),
            np.mean((F.argmax(1)==C.argmax(1))),d.mean(),d.std(),np.mean(np.abs(d)),F.shape[1],
            float(key[1]=='LR'),float(key[1]=='ET'),float(key[2]=='up')]
def predict(second=False):
    phases=['legacy','new','extra','validation','random','openml','hold']
    if second:phases=phases[:4]+['freshom']
    with ProcessPoolExecutor(6) as pp:
        vals=list(pp.map(feat,[(ph,k) for ph in phases for k in range(len(panel(ph)[0]))],chunksize=8))
    a=pd.DataFrame(vals,columns=['panel',*idx]+['x'+str(i) for i in range(len(vals[0])-5)]).set_index(['panel',*idx])
    assert a.index.is_unique and np.isfinite(a.values).all()
    old=combine(compare(),'top').pivot(index=['panel',*idx],columns='arm',values='net')
    # Learn the value of initiating a label purchase (Keep routes stay fixed).
    routes=pd.concat([panel(ph)[0].assign(panel=ph) for ph in phases[:4]]).set_index(['panel',*idx])
    old=old.loc[routes.index[routes.main!='Keep']]
    out=[]
    for targets in ([['freshom']] if second else [['openml','hold'],['random']]):
        z=old if targets!=['random'] else old.loc[old.index.get_level_values('panel').isin(['legacy','new'])]
        test=a.loc[a.index.get_level_values('panel').isin(targets)]
        assert not set(z.index.get_level_values('task'))&set(test.index.get_level_values('task'))
        X=a.loc[z.index]
        y=z[['UniformCoin','SF']].mean(1)
        # Three targets measure mean reward and sensitivity to outlying payoffs.
        Y=np.stack([y,y.clip(-.006,.006),y>0],axis=1)
        fit=ExtraTreesRegressor(n_estimators=256,min_samples_leaf=12,max_features=.7,random_state=1508,n_jobs=6)
        pred=fit.fit(X,Y).predict(test)
        out.append(pd.DataFrame(pred,index=test.index,columns=['raw','bounded','winprob']))
    pd.concat(out).reset_index().to_csv('gateB15.csv.gz' if second else 'gate15.csv.gz',index=False)
def assess():
    from analysis15 import analysis
    gate=pd.read_csv('gate15.csv.gz').set_index(idx)
    out=[];details=[]
    for ph in ['openml','hold','random']:
        x=analysis(ph)
        base=x.query('arm=="Carry_IPW"').set_index(idx).sort_index()
        ref=x.query('arm=="SFBet"').set_index(idx).sort_index()
        g=gate.loc[base.index]
        cols=['net','T','bad','harm','release']
        arms={'Carry_IPW':base,'SFBet':ref}
        if ph!='random':
            hybrid=x.query('arm=="Hybrid"').set_index(idx).sort_index()
            lr=base.index.get_level_values('model')=='LR'
            swap=base.copy()
            swap.loc[lr,cols]=hybrid.loc[lr,cols].values
            arms.update(Hybrid=hybrid,LRGuard=swap)
        for name,z in arms.items():
            for tag,allow in [('Always',g.raw.notna()),('Mean',g.raw>0),('Bounded',g.bounded>0),('Win',g.winprob>.5)]:
                y=z[cols].mul(allow,axis=0)
                y['admit']=(allow&(base.gate!='Keep')).astype(float)
                y=y.groupby('task').mean()
                details.append(y.assign(cohort=ph,arm=name,gate=tag).reset_index())
                for cmp in dict.fromkeys([name,'Carry_IPW','SFBet','Hybrid','Keep']):
                    if cmp!='Keep' and cmp not in arms:continue
                    if cmp==name and tag=='Always':continue
                    diff=y.net-(arms[cmp].net.groupby('task').mean() if cmp!='Keep' else 0)
                    out.append([*stats(ph,name+'_'+tag,cmp,diff),diff.sort_values().iloc[:-2].mean(),*y.mean()])
    pd.concat(details).to_csv(D/'retry_tasks.csv',index=False)
    tab=pd.DataFrame(out,columns=[*pd.read_csv(HERE/'contrasts.csv').columns,'without_top2',*cols,'admit'])
    tab.to_csv(D/'retry.csv',index=False)
    print(tab.query('(arm.str.startswith("LRGuard") and ref=="Hybrid") or (arm.str.startswith("Carry_IPW") and ref=="SFBet")',engine='python')[['cohort','arm','ref','win','tie','loss','delta','low','high','net','admit']].to_string(index=False))
if __name__=='__main__':
    predict()
    assess()
