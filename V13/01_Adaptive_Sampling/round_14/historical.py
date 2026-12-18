from policy import *
def compare():
    cols=['task','model','kind','split','arm','net','bad','harm','T','gain','release','panel']
    old=[pd.read_csv(p+'.csv.gz').query('budget==24 and arm=="UniformCoin"')[cols] for p in ['dev','extra','validation']]
    old=pd.concat(old)
    assert len(old)==3600
    a=pd.concat([old]+[pd.read_csv(ph+'14.csv.gz')[cols] for ph in ['legacy','new','extra','validation']])
    assert len(a)==21600 and not a.duplicated(cols[:5]).any()
    return a
if __name__=='__main__':
    a=compare()
    for keys in [['task'],['panel'],['model','kind']]:
        b=a.pivot_table(index=keys,columns='arm',values='net')
        z=b.sub(b.UniformCoin,axis=0)
        print(z if len(keys)>1 or keys==['panel'] else pd.concat([z.mean(),(z>1e-12).sum(),(z< -1e-12).sum()],axis=1))
