from sf_online import *
from policy import panel,prep,idx,get,forecasts,trial,settings
def check():
    err=0;n=0;queries=0
    for ph in ['openml','random','extra']:
        for k in range(0,len(panel(ph)[0]),23):
            row,data,cl=prep(ph,k,'main',5,14499)
            F,C,y,_=get(tuple(row[r] for r in idx),True)
            if data is None:
                assert conditional(Plan('Keep',(),()),lambda i:1/0,cl[0])[0]==[]
                continue
            (d,q,w,hist,mu,_),(eta,rho,low,fr,cut)=data
            p=plan(F,C,row.model,row.kind,row.main,forecasts(ph)[str(k)],hist)
            delta,w,q,lr,u,s,v,t=p.data
            z,h=trial(d,[q,w,w/eta+rho*q,u,s,v,t,mu,lr[np.arange(128),y]],cl,
                      [low,fr,cut,.95,1.,p.params[-1],0.,0])
            for j,clocks in enumerate(cl):
                got=[]
                def reveal(i):
                    assert i not in got and len(got)<24
                    got.append(i)
                    return y[i]
                asked,left,step,pr=conditional(p,reveal,clocks)
                assert got==asked==h[j,:int(z[j,0])].tolist()
                assert not set(asked)&set(left) and len(asked)+len(left)==128
                err=max(err,abs(pr-z[j,2]),abs(step-z[j,6]))
                n+=1;queries+=len(asked)
    assert n>=300 and err<1e-9
    print('online paths',n,'queries',queries,'max error',err)
if __name__=='__main__':check()

def models():
    from prepare import jobs,CAL,train_item,item_model
    from apply import fit_route
    import joblib
    X,Y=zip(*(train_item(j) for j in jobs(CAL)))
    item_est=item_model(np.vstack(X),np.vstack(Y))
    router=fit_route(.03)
    class_est=joblib.load('models/all.joblib')
    n=0;err=0
    for k in range(0,1200,35):
        row,data,_=prep('openml',k,'main',1,1)
        F,C,y,_=get(tuple(row[r] for r in idx),True)
        p=from_models(F,C,row.model,row.kind,router,item_est,class_est)
        assert p.gate==row.main
        if data is None:continue
        ref=plan(F,C,row.model,row.kind,row.main,forecasts('openml')[str(k)],data[0][3])
        for x,z in zip(p.data,ref.data):err=max(err,np.abs(x-z).max())
        n+=1
    print('fitted plan check',n,'active pools',err)
    assert err<1e-9 and n>8
if __name__=='__main__':models()
