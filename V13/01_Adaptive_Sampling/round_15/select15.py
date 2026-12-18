from value15 import *
def calibrate():
    a=pd.read_csv('cal15.csv.gz')
    x=pd.read_csv('cal14.csv.gz')
    extra=x[(x.kind=='up')&(x.model!='LR')&(x.arm=='Strong')].assign(arm='SF')
    z=pd.concat([a,extra],ignore_index=True)
    assert not z.duplicated(idx+['arm']).any() and z.groupby(['arm','task']).size().eq(60).all()
    tab=z.groupby(['task','arm']).net.mean().unstack()
    y=tab.sub(tab.SFBet,axis=0)
    loo=(y.sum()-y)/5
    choice=loo[GRID].idxmax(axis=1)
    oof=pd.Series({i:y.loc[i,j] for i,j in choice.items()})
    y['OOF']=oof
    y['choice']=choice
    y.to_csv(D/'calibration.csv')
    summary=pd.DataFrame(dict(mean=y.drop(columns='choice').mean(),median=y.drop(columns='choice').median(),worst=loo.min()))
    print(summary)
    winner=summary.loc[GRID].worst.idxmax()
    print(choice,winner)
    summary.to_csv(D/'screen.csv')
if __name__=='__main__':calibrate()
