"""Finite-grid fractional optimization of a public surrogate."""
import numpy as np
def solve(delta,prior,b,u0):
    grid=np.column_stack([b[:,None]*np.array([1.02,1.08,1.2,1.45,1.8,2.5,4.,8.]),u0])
    assert (grid+delta.min(1)[:,None]>0).all()
    growth=np.exp((np.log(grid[:,:,None]+delta[:,None,:])*prior[:,None,:]).sum(2))
    rate=1.
    for turn in range(64):
        val=growth-rate*grid
        ix=(np.arange(len(b)),val.argmax(1))
        u,g=grid[ix],growth[ix]
        nxt=g.sum()/u.sum()
        if abs(rate-nxt)<1e-13:break
        rate=nxt
    else:raise ArithmeticError('fractional solver')
    assert abs((growth-nxt*grid).max(1).sum())<1e-10*sum(u)
    return u,g,growth[:,-1],nxt
