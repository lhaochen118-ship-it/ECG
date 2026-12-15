import sys, time, numpy as np
sys.path.insert(0, 'research_v3/jobs/D-ARD'); import sim_d4 as S, sim_d as SD
from research_v1.lib import tasks, models
t = time.time(); SD.warmup(); print('warmup', round(time.time() - t, 1), flush=True)
t = time.time(); X, y, meta = tasks.load('house_prices_ames'); print('load', round(time.time() - t, 1), flush=True)
y = np.asarray(y, float); tr, te = S.split('house_prices_ames', 0, len(y)); tr = tr[:500]
Xt, Xq = X.iloc[tr].reset_index(drop=True), X.iloc[te].reset_index(drop=True)
t = time.time(); prep = models.NumericPrep().fit(Xt); Zt, Zq = prep.transform(Xt), prep.transform(Xq); print('prep', Zt.shape, round(time.time() - t, 1), flush=True)
for arm in ('B0', 'LGB', 'M2', 'M1'):
    t = time.time()
    if arm == 'B0': SD.d03.b0(Zt, y[tr], Zq)
    elif arm == 'M2': SD.m2(Zt, y[tr], Zq, np.random.default_rng(0), 800, 50)
    elif arm == 'M1': SD.d03.m1(Zt, y[tr], Zq, np.random.default_rng(0))
    else: SD.d03.lgb_fit('regression', Xt, y[tr], Xq, 0)
    print(arm, round(time.time() - t, 1), flush=True)
