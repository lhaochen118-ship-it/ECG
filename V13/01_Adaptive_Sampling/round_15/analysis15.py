from value15 import *
from results import combine,stats
def analysis(ph):
    if ph=='hold':a=pd.read_csv('paired.csv.gz')
    else:
        x=pd.read_csv(('dev15' if ph=='openml' else 'rand15')+'.csv.gz')
        x=pd.concat([x,pd.read_csv(('alt15' if ph=='openml' else 'cv15')+'.csv.gz')],ignore_index=True)
        old=pd.read_csv(ph+'14.csv.gz')
        parts=[x,combine(old,ph).query('arm in ["UniformCoin","SF","SFBet"]')]
        if ph=='random':
            parts.append(old.query('kind=="up" and model!="LR" and arm=="BetOnly"').assign(arm='SFBet'))
        else:parts.append(pd.read_csv('prec14.csv.gz').query('arm=="Hybrid"'))
        a=pd.concat(parts,ignore_index=True)
    assert not a.duplicated(idx+['arm']).any() and a.groupby(['task','arm']).size().eq(60).all()
    assert a.groupby(idx).gate.nunique().max()==1
    assert (a.net-a.gain+a['T']*.03/128).abs().max()<1e-11
    if ph!='hold':a['overlap']=np.nan
    a['gain']=a.net+a['T']*.03/128
    a['cost']=a['T']*.03/128
    return a.assign(cohort=ph)
def summarize(phases):
    a=pd.concat([analysis(ph) for ph in phases],ignore_index=True)
    cols=['net','gain','cost','T','bad','harm','release','overlap']
    for file,extra in [('overall',[]),('strata',['model','kind']),('by_task',['task'])]:
        a.groupby(['cohort','arm']+extra)[cols].mean().to_csv(D/(file+'.csv'))
    out=[];loo=[]
    for ph,x in a.groupby('cohort'):
        y=x.pivot_table(index='task',columns='arm',values='net')
        y['Keep']=0
        for arm in y:
            for ref in ['SFBet','SF','UniformCoin','Hybrid','Keep','Carry']:
                if ref not in y or ref==arm or arm in ['SFBet','UniformCoin','Keep','Hybrid']:continue
                if ref=='Carry' and 'IPW' not in arm:continue
                diff=y[arm]-y[ref]
                rem=diff.sort_values().iloc[:-2]
                out.append([*stats(ph,arm,ref,diff),rem.mean()])
                for t,z in diff.items():loo.append([ph,arm,ref,t,z,(diff.sum()-z)/(len(diff)-1)])
    s=pd.DataFrame(out,columns=[*pd.read_csv(HERE/'contrasts.csv').columns,'without_top2'])
    s.to_csv(D/'contrasts.csv',index=False)
    pd.DataFrame(loo,columns=['cohort','arm','ref','task','delta','omitted_mean']).to_csv(D/'leave_one_out.csv',index=False)
    print(s.query('ref=="SFBet" or arm=="Carry"')[['cohort','arm','ref','win','tie','loss','delta','low','high','median','without_top2']].to_string(index=False))
if __name__=='__main__':summarize(sys.argv[1:])
