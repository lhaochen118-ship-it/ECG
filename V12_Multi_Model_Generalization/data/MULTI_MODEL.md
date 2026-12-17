# Additional evaluation datasets for Multi-model Generalization

See holdout.json for source GitHub repositories, exact mirror paths and Git blob hashes. These copies are the unmodified mirror files. Mirrors can include recoding, missing-value handling, removed identifiers or changes of order relative to upstream. Keep the attribution and license notices. The five UCI sources below are credited under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No endorsement. These are historical classification benchmarks with no intended individual, credit or clinical use.

- penguins.csv from mwaskom/seaborn-data. Palmer Archipelago penguin data collected by K. Gorman and Palmer Station Antarctica LTER. See [Horst, Hill and Gorman, palmerpenguins](https://allisonhorst.github.io/palmerpenguins/) and its [CC0 license](https://allisonhorst.github.io/palmerpenguins/LICENSE.html). Predict the species column. Location and sex included.
- australian.csv from akmand/datasets. R. Quinlan (1987). [Statlog Australian Credit Approval](https://doi.org/10.24432/C59012). Mirror preprocessing includes numeric coding. Last column is the class.
- diabetes.csv from akmand/datasets. [Early Stage Diabetes Risk Prediction](https://doi.org/10.24432/C5VG8H), 2020. Last column is the class.
- breast-cancer-wisconsin.csv from jbrownlee/Datasets. W. Wolberg (1992). [Breast Cancer Wisconsin Original](https://doi.org/10.24432/C5HP4Z). No header, last column is the class. Different benchmark from Diagnostic Wisconsin used in historical calibration. Possible related source population.
- abalone.csv from jbrownlee/Datasets. W. Nash, T. Sellers, S. Talbot, A. Cawthorn and W. Ford (1994). [Abalone](https://doi.org/10.24432/C55C7W). No header. We discretize the last column into at most 8, 9–10 and at least 11 rings for this study.
- winequality-white.csv from jbrownlee/Datasets. P. Cortez, A. Cerdeira, F. Almeida, T. Matos and J. Reis (2009). [Wine Quality](https://doi.org/10.24432/C56S3T). No header. Class is the original score. The red wine subset is a separate development benchmark.

Exact feature duplicates are grouped. Categorical fields are one-hot encoded, training data supply numeric imputation and scaling statistics. A subset sensitivity excludes both Wisconsin Original and white wine.
