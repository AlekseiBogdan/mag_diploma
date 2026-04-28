| run_id | label | train_rows | validation_rows | test_rows | test_label_0 | test_label_1 | threshold | validation_fpr | test_fpr | test_recall | test_precision | test_f1 | test_accuracy | test_fp | test_fn | roc_auc | pr_auc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| main_rewrite_negative | Main: Rewrite-Human negative | 5274 | 1143 | 1264 | 445 | 819 | 0.6386 | 0.0289 | 0.0562 | 0.9426 | 0.9686 | 0.9554 | 0.9430 | 25 | 47 | 0.9907 | 0.9946 |
| rewrite_positive | Rewrite-Human positive | 5274 | 1143 | 1264 | 267 | 997 | 0.6387 | 0.0175 | 0.0524 | 0.8847 | 0.9844 | 0.9319 | 0.8979 | 14 | 115 | 0.9724 | 0.9928 |
| no_rewrite_human | Exclude Rewrite-Human | 4576 | 991 | 1086 | 267 | 819 | 0.5355 | 0.0263 | 0.0599 | 0.9866 | 0.9806 | 0.9836 | 0.9751 | 16 | 11 | 0.9971 | 0.9990 |
| embedding_logreg | Embeddings + Logistic Regression | 5274 | 1143 | 1264 | 445 | 819 | 0.8589 | 0.0289 | 0.0472 | 0.4090 | 0.9410 | 0.5702 | 0.6005 | 21 | 484 | 0.8831 | 0.9206 |
