import numpy as np
def updates(F,C,bank):
    """Reserve resolution for stable directions and subdivide high dispersion groups."""
    fam=bank['Family']
    gen=np.arange(3,len(C))
    family=(gen-3)%5
    base=list(C[:3])
    for j in range(5):
        ids=gen[family==j]
        # Ordered by the same estimation parameter block in generate.py.
        for block in np.array_split(ids,4):
            base.append(C[block].mean(0))
    blocks=np.array(base)
    # Reduce dispersion of each estimated witness, keeping the original mean fixed.
    center=C.mean(0)
    shrink=.5*(fam+center)
    # Protect extreme alternatives by one representative per family in residual norm.
    far=[C[:3]]
    for j in range(5):
        g=C[gen[family==j]]
        far.append(g[[np.linalg.norm((g-g.mean(0)).reshape(len(g),-1),axis=1).argmax()]])
    plus=np.concatenate([fam,*far[1:]])
    return [('BlocksMax',blocks,False),('BlocksAuditMax',blocks,True),
            ('ShrinkMax',shrink,False),('ShrinkAuditMax',shrink,True),
            ('RareMax',plus,False),('RareAuditMax',plus,True)]
