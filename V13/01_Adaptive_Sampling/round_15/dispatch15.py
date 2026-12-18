"""Pre-query dispatch. Public raw is the mean forecast from the frozen admission model."""
from decision import geometry
def weights(F,C,model,gate,raw):
    q=geometry(F,C)[1].mean()
    if gate=='Keep' or (raw<=0 and q<=.03):
        return {'Keep':1.,'Carry_IPW':0.,'Hybrid':0.}
    p=1/(1+(q/.25)**4) if model=='LR' else 1.
    return {'Keep':0.,'Carry_IPW':p,'Hybrid':1.-p}
def choose(F,C,model,gate,raw,rng):
    prob=weights(F,C,model,gate,raw)
    if prob['Keep']:return 'Keep'
    return 'Carry_IPW' if rng.random()<prob['Carry_IPW'] else 'Hybrid'
def verify():
    import pandas as pd,numpy as np
    from value15 import panel,get,D,idx
    from analysis15 import analysis
    est=pd.concat([pd.read_csv(f'gate{tag}15.csv.gz') for tag in ('','B')]).set_index(idx)
    tab=pd.read_csv(D/'mixture_tasks.csv').query('arm=="SoftLR_Hard"').set_index('task')
    err=0
    for ph in ['hold','freshom','openml']:
        x=pd.read_csv('pairedB.csv.gz') if ph=='freshom' else analysis(ph)
        y=x.pivot(index=idx,columns='arm',values='net')
        vals=[]
        for _,row in panel(ph)[0].iterrows():
            job=tuple(row[k] for k in idx)
            p=weights(*get(job),row.model,row.main,est.loc[job,'raw'])
            assert np.isclose(sum(p.values()),1) and min(p.values())>=0
            vals.append([job[0],sum(p[k]*y.loc[job,k] for k in ('Hybrid','Carry_IPW'))])
        a=pd.DataFrame(vals,columns=['task','net']).groupby('task').net.mean()
        err=max(err,(a-tab.loc[a.index,'net']).abs().max())
    assert err<1e-12
    print('dispatch',err)
if __name__=='__main__':verify()
