import numpy as np
from tests import assertions as pytest
from reference.vector_core import *
from scipy.optimize import linprog

def fixture(seed=3,n=300,m=90,k=3):
    rng=np.random.default_rng(seed)
    x=rng.uniform(-.5,.5,(n,2)); t=rng.uniform(-.5,.5,(m,2))
    phi=np.column_stack([np.full(n,.5),x]); pt=np.column_stack([np.full(m,.5),t])
    f=np.full(m,.5); m0s=np.full(n,.5); m0t=f.copy()
    cand=np.clip(f[:,None]+rng.uniform(-.2,.2,(m,k)),0,1)
    p=prepare(phi,pt,f,cand,m0s,m0t,.3,.02,.03)
    return rng,phi,pt,f,cand,m0s,m0t,p

def test_exact_contrast():
    rng,_,_,f,c,_,_,p=fixture()
    y=rng.uniform(0,1,len(f)); a=np.array([.2,.3,.1])
    pred=predict(f,c,a)
    gain=np.mean((y-f)**2-(y-pred)**2)
    assert gain==pytest.approx(oracle_gain(p,y,a),abs=1e-14)

def test_q_psd():
    *_,p=fixture(); assert np.linalg.eigvalsh(p.Q).min()>=-1e-12

def test_exact_fallback():
    _,_,_,f,c,*_=fixture(); assert np.array_equal(predict(f,c,np.zeros(c.shape[1])),f)

def test_simplex_projection():
    x=project_simplex_cap([3,-1,2]); assert np.all(x>=0) and x.sum()<=1
    assert np.allclose(x,[1,0,0])

def test_valid_prediction_range():
    rng,_,_,f,c,*_=fixture()
    for _ in range(100):
        a=rng.dirichlet(np.ones(c.shape[1]+1))[:-1]
        assert np.all((predict(f,c,a)>=0)&(predict(f,c,a)<=1))

def test_shapes_and_feature_only():
    _,phi,pt,f,c,ms,mt,p=fixture()
    p2=prepare(phi,pt,f,c,ms,mt,.3,.02,.03)
    assert np.array_equal(p.W,p2.W)
    assert p.W.shape==(len(phi),c.shape[1])
    assert p.M.shape==(phi.shape[1],c.shape[1])
    assert not p.W.flags.writeable

def test_bias_exact_support_relaxation():
    *_,p=fixture(); a=np.array([.4,.1,.3]); M=p.M@a; w=p.W@a; d=p.D@a
    theta=p.R*M/np.linalg.norm(M)
    es=-p.eps_s*np.sign(w); et=p.eps_t*np.sign(d)
    attained=M@theta-w@es+d@et/len(d)
    assert attained==pytest.approx(penalties(p,a)[:3].sum())

def test_bias_random_worst_cases():
    rng,phi,pt,f,c,ms,mt,p=fixture()
    for _ in range(100):
        th=rng.normal(size=phi.shape[1]); th*=p.R/np.linalg.norm(th)
        es=rng.uniform(-p.eps_s,p.eps_s,len(phi)); et=rng.uniform(-p.eps_t,p.eps_t,len(pt))
        ms_true=ms+phi@th+es; mt_true=mt+pt@th+et
        b=p.D.T@(mt_true-f)/len(f); bh=b_estimate(p,ms_true)
        a=rng.dirichlet(np.ones(c.shape[1]+1))[:-1]
        assert abs(a@(b-bh))<=penalties(p,a)[:3].sum()+1e-12

def test_lcb_zero_and_concave():
    *_,p=fixture(); bh=np.array([.1,.2,-.1]); a=np.array([.3,.2,.4]); b=np.array([.1,.4,.1])
    assert lcb(p,bh,np.zeros(3))==0
    assert lcb(p,bh,.3*a+.7*b)>=.3*lcb(p,bh,a)+.7*lcb(p,bh,b)-1e-12

def test_population_penalty():
    _,phi,pt,f,c,ms,mt,p=fixture()
    pp=prepare(phi,pt,f,c,ms,mt,.3,.02,.03,alpha=.04,delta=.01,mode="population")
    a=np.array([.2,.3,.1]); bh=np.ones(3)*.2
    assert lcb(pp,bh,a)<lcb(p,bh,a) # here population penalty dominates difference

def test_radius_monotone():
    assert noise_radius(.01,.5,4)>noise_radius(.05,.5,4)>noise_radius(.05,.5,1)

def test_sharp_tv():
    for k in [1,1.01,2,5,10,100]:
        q=1/np.sqrt(k); r=np.sqrt(k); p=(1-q)/(r-q) if k>1 else .5
        tv=.5*(p*abs(r-1)+(1-p)*abs(q-1))
        assert 2*tv==pytest.approx(sharp_tv_penalty(1,k))
        assert sharp_tv_penalty(1,k)<=.5*(k-1)+1e-12

def test_no_identification_direction():
    phi=np.array([[.5,0],[.5,0]])
    pt=np.array([[.5,.5]])
    p=prepare(phi,pt,[.5],[[.8]],[.5,.5],[.5],.4,0,0)
    v=np.array([0,.4])
    assert np.allclose(phi@v,0)
    assert abs((p.C@v)[0])>0
    assert penalties(p,[1])[0]>=abs((p.C@v)[0])-1e-12

def test_reject_invalid_input():
    _,phi,pt,f,c,ms,mt,_=fixture()
    with pytest.raises(ValueError): prepare(phi,pt,f,c,ms,mt,.3,-.1,.03)
    with pytest.raises(ValueError): prepare(phi,pt,f,c,ms,mt,.3,.02,.03,alpha=.08)
    with pytest.raises(ValueError): prepare(phi,pt,f,c,ms,mt,.3,.02,.03,lambda0=0)
    with pytest.raises(ValueError): prepare(phi,pt,f,c,ms,mt,.3,.02,.03,mode="population")
    with pytest.raises(ValueError): predict(f,c,[.5,.5,.5])

def test_fail_closed_unknown():
    _,phi,pt,f,c,ms,mt,_=fixture()
    p=prepare(phi,pt,f,c,ms,mt,.3,.02,.03,assumption_status="INVALID_UNKNOWN")
    assert certify(p,ms)["status"]=="ABSTAIN_ASSUMPTION"

def test_strong_signal_and_oracle():
    n=800; m=300
    phi=np.ones((n,1)); pt=np.ones((m,1)); f=np.full(m,.3)
    c=np.column_stack([np.full(m,.7),np.full(m,.2)])
    p=prepare(phi,pt,f,c,np.full(n,.3),f,.5,0,0,assumption_status="KNOWN_VALID")
    y=np.full(n,.7); v=certify(p,y)
    assert v["status"]=="CERTIFIED_KNOWN_MODEL"
    assert 0<v["lcb"]<=oracle_gain(p,np.full(m,.7),v["a"])+1e-12
    assert v["a"].sum()<=1+1e-12

def test_no_update_null_exact():
    n=80; m=40; f=np.full(m,.5); c=np.column_stack([f+.2,f-.2])
    p=prepare(np.ones((n,1)),np.ones((m,1)),f,c,np.full(n,.5),f,.1,0,0)
    assert certify(p,np.full(n,.5))["status"]=="NO_UPDATE"

def test_zero_feature_map():
    n=10;m=3
    p=prepare(np.empty((n,0)),np.empty((m,0)),np.zeros(m),np.ones((m,1)),np.zeros(n),np.ones(m),0,0,0)
    assert np.all(p.W==0) and certify(p,np.zeros(n))["lcb"]>0

def test_vlabel_only_bhat():
    rng,*_,p=fixture()
    w0=p.W.copy(); b0=b_estimate(p,np.zeros(len(p.W))); b1=b_estimate(p,np.ones(len(p.W)))
    assert np.array_equal(w0,p.W) and not np.allclose(b0,b1)

def test_conditional_noise_ball_micro():
    # Diagnostic smoke, not a claim of calibrated power.
    rng,*_,p=fixture()
    q,_r=np.linalg.qr(p.W,mode="reduced")
    for _ in range(100):
        xi=rng.choice([-.5,.5],len(p.W))
        # Cauchy-Schwarz deterministic inequality for every random direction.
        a=rng.dirichlet(np.ones(p.W.shape[1]+1))[:-1]
        assert abs((p.W@a)@xi)<=np.linalg.norm(q.T@xi)*np.linalg.norm(p.W@a)+1e-12
