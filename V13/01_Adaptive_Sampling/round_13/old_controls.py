"""Use saved V12 controls. Never substitute cap 64 data for a cap 24 comparator."""
from terminal import res,idx
from pathlib import Path
import pandas as pd
def extract():
    dest=Path(__file__).parent
    coin=pd.read_csv(res/'coin_rows.csv.gz')
    transfer=pd.read_csv(res/'transfer_rows.csv.gz')
    main=pd.concat([pd.read_csv(res/(ph+'.csv.gz')) for ph in ['new','legacy']])
    other=main.query('price=="main" and arm in ["FrozenLearned","NoFeedback"]').assign(budget=64)
    x=pd.concat([coin.assign(protocol='terminal'),transfer.assign(protocol='terminal'),other.assign(protocol='continuous')])
    a=x.groupby(['panel','protocol','budget','arm'])[['net','bad','loss','labels','release']].mean()
    a.to_csv(dest/'old_controls.csv')
    merged=pd.read_csv('dev.csv.gz').query('budget!=16 and arm=="UniformCoin"').merge(
      coin,on=['panel',*idx,'arm','budget'],validate='1:1')
    assert len(merged)==2400
    print('matched historical controls',len(merged),'max error',abs(merged.net_x-merged.net_y).max())
    assert abs(merged.net_x-merged.net_y).max()<1e-11
if __name__=='__main__':extract()
