import numpy as np
from hashlib import sha256
from time import perf_counter
from scipy.spatial.distance import cdist

def points(F,C):
    return (C-F).reshape(len(C),-1)/np.sqrt(2*len(F))

def order(C):
    return np.array(sorted(range(len(C)),key=lambda i:sha256(C[i].astype('<f8').tobytes()).digest()))

def project(X,r):
    if r is None:
        return X,0.
    if r==0:
        return X[:,:0],np.linalg.norm(X,axis=1).max()
    _,_,v=np.linalg.svd(X,full_matrices=False)
    Y=X@v[:r].T
    return Y,np.linalg.norm(X-Y@v[:r],axis=1).max()

def cover(X,Y,eps,cap=None):
    """Inputs in hash order. Linear storage farthest traversal."""
    assert eps>=0 and (cap is None or cap>=1)
    near=np.full(len(X),np.inf)
    g=np.zeros(len(X),int)
    centers=[]
    while near.max()>eps and len(centers)<(cap or len(X)):
        j=near.argmax()
        d=np.linalg.norm(Y-Y[j],axis=1)
        g[d<near]=len(centers)
        near=np.minimum(near,d)
        centers.append(j)
    c=np.array(centers)
    R=np.linalg.norm(X-X[c[g]],axis=1).max()
    return c,g,near.max(),R

def clusters(F,C,seed):
    start=perf_counter()
    idx=order(C)
    X=points(F,C[idx])
    Y,delta=project(X,4)
    sv=perf_counter()
    c,g,rad,R=cover(X,Y,.03,len(C)//4-1)
    J=len(c)
    end=perf_counter()
    assert R<=np.hypot(rad,2*delta)+1e-10
    far=cover(X,X,0,J)[0]
    assert len(far)==J
    rand=np.random.default_rng(seed+14200).choice(len(X),J,replace=False)
    med=[]
    for j in range(J):
        rows=np.where(g==j)[0]
        D=X[rows]
        med.append(rows[np.linalg.norm(D-D.mean(0),axis=1).argmin()])
    base=np.arange(3)
    fam=np.r_[np.arange(3),3+(np.arange(len(C)-3)%5)]
    W=np.eye(8)[fam].T
    W/=W.sum(1,keepdims=True)
    return dict(Cover=C[idx[c]],Random=C[idx[rand]],Far=C[idx[far]],Medoid=C[idx[med]],
                Base=C[base],Family=np.einsum('jk,kic->jic',W,C)),dict(
        J=J,delta=delta,projected=rad,radius=R,unique=len(np.unique(X,axis=0)),
        svd_ms=1000*(sv-start),cover_ms=1000*(end-sv),centers='.'.join(map(str,idx[c])))

def transfer(P,H):
    return ((P*P-H*H).sum(-1)/2-(P-H).min(-1))
