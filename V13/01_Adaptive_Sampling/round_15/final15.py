from confirm15 import *
from results import ci
def cluster(t):
    if t in ['hold41144','hold41145','hold41156','hold41158','hold41164']:return 'automl'
    if t in ['freshom1498','freshom1506','freshom1523']:return 'healthB'
    return t
def report():
    b=compose(pd.read_csv('pairedB.csv.gz'))
    a=pd.read_csv('paired.csv.gz')
    keys=['net','gain','T','bad','harm','release','cost','overlap','seconds']
    b.groupby(['arm','task'])[keys].mean().to_csv(D/'by_taskB.csv')
    b.groupby(['arm','model','kind'])[keys].mean().to_csv(D/'strataB.csv')
    b.groupby(['arm'])[keys].mean().to_csv(D/'overallB.csv')
    contrasts=[];loo=[]
    for x,ph,arm,ref in [(a,'hold','Carry_IPW','SFBet'),(b,'freshom','LRGuard_Dual','Hybrid')]:
        assert (x.groupby(idx).seed.nunique()==1).all() and x.groupby(idx).offset.nunique().max()==1
        assert x['T'].between(0,24).all() and x['hash'].str.len().eq(64).all()
        for cost in [.03,.003]:
            y=x.assign(U=x.gain-cost*x['T']/128).pivot_table(index='task',columns='arm',values='U')
            y['Keep']=0.
            for tag in dict.fromkeys([arm,'Carry_IPW','LRGuard','Hybrid','SFBet','UniformCoin']):
                if tag not in y:continue
                for other in dict.fromkeys([ref,'SFBet','LRGuard','SF','UniformCoin','Keep']):
                    if other not in y or other==tag:continue
                    d=y[tag]-y[other]
                    t=stats(ph,tag,other,d)
                    t[10:12]=ci(d,d.index.map(cluster))
                    contrasts.append([cost,*t,d.sort_values().iloc[:-2].mean()])
                    if cost==.03 and tag==arm and other==ref:
                        for task,v in d.items():loo.append([ph,task,cluster(task),v,(d.sum()-v)/(len(d)-1)])
        # Timing columns in the raw rows include simulation only.
        if ph=='freshom':
            print('extra skips',sum(x.query('arm=="LRGuard_Dual"').gate=='Keep')-sum(x.query('arm=="Hybrid"').gate=='Keep'))
    table=pd.DataFrame(contrasts,columns=['price',*pd.read_csv(D/'contrasts.csv').columns])
    table.to_csv(D/'sensitivity.csv',index=False)
    pd.DataFrame(loo,columns=['panel','task','family','delta','leave_one_out']).to_csv(D/'omissions.csv',index=False)
    print(table.query('arm=="LRGuard_Dual" or (cohort=="hold" and arm=="Carry_IPW" and ref=="SFBet")')[['price','arm','ref','win','tie','loss','delta','low','high','cluster_low','cluster_high','median','without_top2']].to_string(index=False))
if __name__=='__main__':report()
