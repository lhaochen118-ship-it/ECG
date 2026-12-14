# B3-SEMISYNTH-REAL tables

rows 270; non-ROW 0

## Geo-mean clean-test MSE (5 reps)

| data | contam | R0 | R2 | RMAVE | SMAVE | LGB | LGB_HUBER |
|---|---|---|---|---|---|---|---|
| abalone | clean 0 | 4.567 | 4.682 | 4.624 | 4.485 | 4.942 | 4.982 |
| abalone | yonly 0.01 | 4.934 | 4.699 | 5.275 | 5.031 | 5.402 | 5.076 |
| abalone | yonly 0.05 | 6.77 | 4.888 | 5.801 | 5.398 | 7.998 | 5.26 |
| california_housing | clean 0 | 4.884e+09 | 4.859e+09 | 4.899e+09 | 4.66e+09 | 3.608e+09 | 3.603e+09 |
| california_housing | yonly 0.01 | 6.027e+09 | 4.797e+09 | 5.504e+09 | 5.738e+09 | 5.129e+09 | 3.752e+09 |
| california_housing | yonly 0.05 | 7.144e+09 | 4.941e+09 | 6.629e+09 | 6.636e+09 | 8.585e+09 | 4.083e+09 |
| wine_quality | clean 0 | 0.5856 | 0.5893 | 0.5715 | 0.574 | 0.5252 | 0.5267 |
| wine_quality | yonly 0.01 | 0.6085 | 0.579 | 0.589 | 0.618 | 0.5674 | 0.5333 |
| wine_quality | yonly 0.05 | 0.7521 | 0.5891 | 0.7219 | 0.6455 | 0.6944 | 0.5629 |

## Gate

```
{
 "wins_yonly5": "0/3",
 "c_win": false,
 "clean_ratio_per_data": {
  "abalone": 1.0438796621383801,
  "california_housing": 1.3486316634909423,
  "wine_quality": 1.1220818932223686
 },
 "clean_geomean_ratio": 1.1646339541287274,
 "c_clean": false,
 "R2_divergent": 0,
 "R2_nonrow": 0,
 "c_div": true
}
```

## Per cell (R2 vs strongest baseline; t-interval of ratio)

```
{
 "per_cell": {
  "abalone|clean|0": {
   "strongest": "SMAVE",
   "ratio": 1.0438796621383801,
   "ci": [
    0.9423854706040261,
    1.1563047001644673
   ],
   "n": 5,
   "win": false,
   "R2_vs_R0": 1.0251233508774618,
   "R2_vs_LGB_HUBER": 0.939747217677686
  },
  "abalone|yonly|0.01": {
   "strongest": "SMAVE",
   "ratio": 0.9339776570986023,
   "ci": [
    0.8777621382001074,
    0.9937934504080065
   ],
   "n": 5,
   "win": true,
   "R2_vs_R0": 0.9522211407057805,
   "R2_vs_LGB_HUBER": 0.9256491090898294
  },
  "abalone|yonly|0.05": {
   "strongest": "LGB_HUBER",
   "ratio": 0.9293167926997271,
   "ci": [
    0.8460064854920979,
    1.0208310645412593
   ],
   "n": 5,
   "win": false,
   "R2_vs_R0": 0.7219386810486851,
   "R2_vs_LGB_HUBER": 0.9293167926997271
  },
  "california_housing|clean|0": {
   "strongest": "LGB_HUBER",
   "ratio": 1.3486316634909423,
   "ci": [
    1.205356936402189,
    1.5089367380248506
   ],
   "n": 5,
   "win": false,
   "R2_vs_R0": 0.9947036616740628,
   "R2_vs_LGB_HUBER": 1.3486316634909428
  },
  "california_housing|yonly|0.01": {
   "strongest": "LGB_HUBER",
   "ratio": 1.278512758911004,
   "ci": [
    1.191847164470638,
    1.3714802731642495
   ],
   "n": 5,
   "win": false,
   "R2_vs_R0": 0.7958408127417225,
   "R2_vs_LGB_HUBER": 1.2785127589109992
  },
  "california_housing|yonly|0.05": {
   "strongest": "LGB_HUBER",
   "ratio": 1.2102121762376392,
   "ci": [
    1.1348892790719842,
    1.2905342737147707
   ],
   "n": 5,
   "win": false,
   "R2_vs_R0": 0.6916796012645287,
   "R2_vs_LGB_HUBER": 1.2102121762376383
  },
  "wine_quality|clean|0": {
   "strongest": "LGB",
   "ratio": 1.1220818932223686,
   "ci": [
    1.1030288832960835,
    1.1414640125606994
   ],
   "n": 5,
   "win": false,
   "R2_vs_R0": 1.0063143334252982,
   "R2_vs_LGB_HUBER": 1.1189068706814662
  },
  "wine_quality|yonly|0.01": {
   "strongest": "LGB_HUBER",
   "ratio": 1.0857325186397653,
   "ci": [
    1.0746523607139498,
    1.0969269180674368
   ],
   "n": 5,
   "win": false,
   "R2_vs_R0": 0.9515637634649233,
   "R2_vs_LGB_HUBER": 1.0857325186397655
  },
  "wine_quality|yonly|0.05": {
   "strongest": "LGB_HUBER",
   "ratio": 1.0464889688310235,
   "ci": [
    0.992331599462821,
    1.1036020242405367
   ],
   "n": 5,
   "win": false,
   "R2_vs_R0": 0.7832334194018152,
   "R2_vs_LGB_HUBER": 1.0464889688310233
  }
 },
 "divergent_by_arm": {
  "R0": 0,
  "R2": 0,
  "RMAVE": 0,
  "SMAVE": 0,
  "LGB": 0,
  "LGB_HUBER": 0
 },
 "nonrow": 0,
 "fit_s_median": {
  "R0": 107.37510228157043,
  "R2": 117.03444743156433,
  "RMAVE": 8.17087697982788,
  "SMAVE": 6.750548839569092,
  "LGB": 0.18861985206604004,
  "LGB_HUBER": 0.23676586151123047
 },
 "rank_R2": {
  "1": 2,
  "2": 24,
  "4": 19
 }
}
```

**Verdict: FAIL**
