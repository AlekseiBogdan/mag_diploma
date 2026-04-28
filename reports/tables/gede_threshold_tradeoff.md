| run_id | label | threshold_source | threshold | validation_fpr | test_fpr | test_recall | test_precision | test_f1 | test_accuracy | test_fp | test_fn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| main_rewrite_negative | Main: Rewrite-Human negative | 0.01 | 0.7909 | 0.0079 | 0.0112 | 0.8059 | 0.9925 | 0.8895 | 0.8703 | 5 | 159 |
| main_rewrite_negative | Main: Rewrite-Human negative | 0.03 | 0.6386 | 0.0289 | 0.0562 | 0.9426 | 0.9686 | 0.9554 | 0.9430 | 25 | 47 |
| main_rewrite_negative | Main: Rewrite-Human negative | 0.05 | 0.5984 | 0.0500 | 0.0674 | 0.9646 | 0.9634 | 0.9640 | 0.9533 | 30 | 29 |
| main_rewrite_negative | Main: Rewrite-Human negative | default_0.5 | 0.5000 | 0.0921 | 0.1303 | 0.9902 | 0.9333 | 0.9609 | 0.9478 | 58 | 8 |
| rewrite_positive | Rewrite-Human positive | 0.01 | 0.7072 | 0.0088 | 0.0300 | 0.8455 | 0.9906 | 0.9123 | 0.8718 | 8 | 154 |
| rewrite_positive | Rewrite-Human positive | 0.03 | 0.6387 | 0.0175 | 0.0524 | 0.8847 | 0.9844 | 0.9319 | 0.8979 | 14 | 115 |
| rewrite_positive | Rewrite-Human positive | 0.05 | 0.6109 | 0.0482 | 0.0674 | 0.8997 | 0.9803 | 0.9383 | 0.9066 | 18 | 100 |
| rewrite_positive | Rewrite-Human positive | default_0.5 | 0.5000 | 0.1579 | 0.1798 | 0.9448 | 0.9515 | 0.9482 | 0.9185 | 48 | 55 |
| no_rewrite_human | Exclude Rewrite-Human | 0.01 | 0.5712 | 0.0088 | 0.0449 | 0.9817 | 0.9853 | 0.9835 | 0.9751 | 12 | 15 |
| no_rewrite_human | Exclude Rewrite-Human | 0.03 | 0.5355 | 0.0263 | 0.0599 | 0.9866 | 0.9806 | 0.9836 | 0.9751 | 16 | 11 |
| no_rewrite_human | Exclude Rewrite-Human | 0.05 | 0.4846 | 0.0439 | 0.0824 | 0.9939 | 0.9737 | 0.9837 | 0.9751 | 22 | 5 |
| no_rewrite_human | Exclude Rewrite-Human | default_0.5 | 0.5000 | 0.0395 | 0.0787 | 0.9927 | 0.9748 | 0.9837 | 0.9751 | 21 | 6 |
| embedding_logreg | Embeddings + Logistic Regression | 0.01 | 0.9124 | 0.0026 | 0.0247 | 0.2796 | 0.9542 | 0.4325 | 0.5245 | 11 | 590 |
| embedding_logreg | Embeddings + Logistic Regression | 0.03 | 0.8589 | 0.0289 | 0.0472 | 0.4090 | 0.9410 | 0.5702 | 0.6005 | 21 | 484 |
| embedding_logreg | Embeddings + Logistic Regression | 0.05 | 0.8050 | 0.0500 | 0.0719 | 0.5360 | 0.9321 | 0.6806 | 0.6741 | 32 | 380 |
| embedding_logreg | Embeddings + Logistic Regression | default_0.5 | 0.5000 | 0.3132 | 0.2966 | 0.8840 | 0.8458 | 0.8645 | 0.8204 | 132 | 95 |
