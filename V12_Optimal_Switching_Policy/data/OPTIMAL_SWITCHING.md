# Six additional classification panels

Unmodified files from akmand/datasets on GitHub. See fresh.json for mirror paths and Git blob SHA-1. Mirrors contain transformations, including recoding, row selections and missing value treatment, and should not be treated as byte-identical UCI distributions. No endorsement. Underlying datasets credited below, CC BY 4.0 <https://creativecommons.org/licenses/by/4.0/>. Use for benchmarking only. These data provide no basis for individual-level decisions.

- Guvenir, H., Acar, B., Muderrisoglu, H., & Quinlan, R. (1997). Arrhythmia. <https://doi.org/10.24432/C5BS32>. Mirror has 420 records and 278 input columns.
- heart.csv has 267 rows and 44 features, consistent with Cios, K., Kurgan, L., & Goodenday, L. (2001). SPECTF Heart. <https://doi.org/10.24432/C5N015>. The mirror documentation links a different Heart Disease page. This is an inferred identification and analyses include a sensitivity excluding this file.
- Dias, D., Peres, S., & Bscaro, H. (2009). Libras Movement. <https://doi.org/10.24432/C5GC82>.
- Mohammad, R. & McCluskey, L. (2012). Phishing Websites. <https://doi.org/10.24432/C51W2X>. Numeric classification attributes and labels only. The mirror cites a Kaggle intermediate copy.
- Breiman, L. & Stone, C. (1984). Waveform Database Generator (Version 2). <https://doi.org/10.24432/C56014>.
- Yeh, I. (2009). Default of Credit Card Clients. <https://doi.org/10.24432/C55S3H>. Only 8192 of the 30000 records are used, sampled by pandas random_state 2102.

The experiment treats each last column as the class. Data are regrouped by identical features and split again for model development. Numeric fields are passed as given, string fields are one-hot encoded. See pools.py.
