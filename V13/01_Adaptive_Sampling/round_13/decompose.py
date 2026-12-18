from summarize import *
def run():
    a=read('validation')
    cols=['Hybrid','BetOnly','DrawOnly','UniformCoin']
    x=a.pivot(index=['task','model','kind','split','gate'],columns='arm',values='net')[cols]
    assert x.shape==(1200,4) and not x.isna().values.any()
    d=pd.DataFrame(dict(total=x.Hybrid-x.UniformCoin,draw_given_bet=x.Hybrid-x.BetOnly,
        bet_given_draw=x.Hybrid-x.DrawOnly,draw_only=x.DrawOnly-x.UniformCoin,bet_only=x.BetOnly-x.UniformCoin))
    d['interaction']=d.total-d.draw_only-d.bet_only
    d.reset_index().to_csv(base/'factorial.csv',index=False)
    g=d.groupby('task').mean()
    rows=[]
    for k,y in g.items():
        w=(y>1e-12).sum()
        l=(y< -1e-12).sum()
        rows.append([k,w,len(y)-w-l,l,y.mean(),*limits(y.values),y.median()])
    out=pd.DataFrame(rows,columns=['effect','win','tie','loss','delta','lo','hi','median'])
    print(out.to_string(index=False,float_format=lambda v:'%.8f'%v))
    out.to_csv(base/'factorial_summary.csv',index=False)
    print(d.groupby(['model','kind']).mean().round(7))
if __name__=='__main__':run()
