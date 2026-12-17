# Adaptive Sampling · six further UCI classification benchmarks

These are unmodified bytes from the two public mirrors recorded in new.json. Mirror files can differ from UCI in their formatting, ordering and omitted fields. The underlying datasets are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Attribution to the UCI Machine Learning Repository and the listed original contributors. No endorsement is implied. Benchmark use only.

- Annealing. https://doi.org/10.24432/C5RW2F
- Molecular Biology (Splice-junction Gene Sequences), 1991. https://doi.org/10.24432/C5M888
- Congressional Voting Records, 1987. https://doi.org/10.24432/C5C01P
- Haberman, S. (1976). Haberman's Survival. https://doi.org/10.24432/C5XK51
- Cortez, P., Cerdeira, A., Almeida, F., Matos, T., & Reis, J. (2009). Wine Quality. Red subset. https://doi.org/10.24432/C56S3T
- Becker, B. & Kohavi, R. (1996). Adult. https://doi.org/10.24432/C5XW20

At runtime the experiment drops the identifier from Splice, treats red wine scores as nominal, and samples 8192 Adult rows with pandas random_state=1201 before normalizing class strings. It encodes categories, groups identical feature vectors and fits imputers within training data. Train/test partitions are regenerated. The historical social and health datasets are used solely to compare algorithms and cannot validate a deployment.
