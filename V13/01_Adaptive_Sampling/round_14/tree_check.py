from pair_eval import *
from decision import evidence
def check():
    count=0
    err=0
    for k in range(0,360,7):
        row,data,clock=prep('cal',k,'main',16,14404)
        if data is None:continue
        z,h=paths(data,clock,BASELINE)
        F,C,y,_=get(tuple(row[c] for c in idx),True)
        d,q,w,*_=data[0]
        eta,rho,low,*_=data[1]
        delta=geometry(F,C)[0]
        for a0 in h[z[:,0]>=24][:3]:
            a=a0[:22][None]
            u=np.setdiff1d(np.arange(128),a)[None]
            i=a0[[22,23]][None];j=i[:,::-1]
            pi,c,m,lq,qr=build(delta,q,w,eta,rho,low,a,d[a],u,i,j)
            for t in range(2):
                order=np.r_[a[0],i[0,t],j[0,t]]
                l,L,Q,_=evidence(d[order][None],q[order][None],w[order][None],w.sum(),q.sum(),rho,eta)
                expect=l+(1-low)*L*Q-np.maximum(np.log(100.),-1-np.log(.0064*L))-1e-10
                err=max(err,abs(m[0,t,y[i[0,t]],t,y[j[0,t]]]-expect[0]))
                count+=1
    assert err<1e-10 and count>40
    print('direct pair margin checks',count,'max error',err)
if __name__=='__main__':check()
