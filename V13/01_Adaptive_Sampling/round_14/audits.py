"""Post hoc sensitivity without fitting or rerunning any policy."""
from results import *
def run():
    a=pd.read_csv('openml14.csv.gz')
    x=combine(a,'openml')
    z=x.groupby(['task','arm'])[['gain','net','bad','harm','T']].mean().unstack()
    dx=z.xs('SF',level=1,axis=1)-z.xs('UniformCoin',level=1,axis=1)
    sens=[]
    for cost in [.003,.03,.1]:
        y=dx.gain-cost*dx['T']/128
        sens.append(stats('openml','cost_'+str(cost),'UniformCoin',y))
    for j in [1,2,3]:
        sens.append(stats('openml','trim_'+str(j),'UniformCoin',dx.net.sort_values()[:-j]))
    sens.append(stats('openml','no_software','UniformCoin',dx.net[dx.index.map(fam)!='software']))
    pd.DataFrame(sens,columns=pd.read_csv(HERE/'contrasts.csv').columns).to_csv(HERE/'sensitivity.csv',index=False)
    summary=[]
    for ph in ['top','openml','random']:
        part=pd.read_csv(HERE/(ph+'_net.csv'))
        y=part.SF-part.UniformCoin
        summary.append([ph,len(y),(part.SF>1e-12).sum(),(part.SF.abs()<=1e-12).sum(),(part.SF< -1e-12).sum(),
                        y.mean(),y.mean()/part.UniformCoin.mean()])
    pd.DataFrame(summary,columns=['cohort','n','above_zero','zero','below_zero','delta','relative_change']).to_csv(HERE/'absolute.csv',index=False)
    assert abs(dx.net.mean()-0.0004829259525326277)<1e-12
    assert np.max(abs(dx.net-dx.gain+dx['T']*.03/128))<1e-12
    assert dx.bad.mean()<.0005 and dx.harm.mean()<.00002
    print('audited openml',len(a),'original rows, absolute net and paired risk identities OK')
if __name__=='__main__':run()
