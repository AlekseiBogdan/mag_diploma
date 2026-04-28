| run_id | label | attack | threshold | fpr | recall | precision | f1 | accuracy | fp | fn | roc_auc | pr_auc | f1_drop_vs_clean | recall_drop_vs_clean | fpr_delta_vs_clean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| embedding_attacked_raw | Embedding attacked test raw | clean | 0.8589 | 0.0472 | 0.4090 | 0.9410 | 0.5702 | 0.6005 | 21 | 484 | 0.8831 | 0.9206 | 0.0000 | 0.0000 | 0.0000 |
| embedding_attacked_raw | Embedding attacked test raw | paragraph_shuffle | 0.8589 | 0.0427 | 0.3626 | 0.9399 | 0.5233 | 0.5720 | 19 | 522 | 0.8548 | 0.9010 | 0.0469 | 0.0464 | -0.0045 |
| embedding_attacked_raw | Embedding attacked test raw | punctuation_noise | 0.8589 | 0.0472 | 0.3883 | 0.9381 | 0.5492 | 0.5870 | 21 | 501 | 0.8784 | 0.9172 | 0.0210 | 0.0208 | 0.0000 |
| embedding_attacked_raw | Embedding attacked test raw | spelling_noise | 0.8589 | 0.0427 | 0.3663 | 0.9404 | 0.5272 | 0.5744 | 19 | 519 | 0.8825 | 0.9204 | 0.0430 | 0.0427 | -0.0045 |
| embedding_attacked_raw | Embedding attacked test raw | unicode_whitespace_noise | 0.8589 | 0.0472 | 0.4090 | 0.9410 | 0.5702 | 0.6005 | 21 | 484 | 0.8831 | 0.9206 | 0.0000 | 0.0000 | 0.0000 |
| tfidf_attacked_normalized | TF-IDF attacked test normalized | clean | 0.6386 | 0.0562 | 0.9426 | 0.9686 | 0.9554 | 0.9430 | 25 | 47 | 0.9907 | 0.9946 | 0.0000 | 0.0000 | 0.0000 |
| tfidf_attacked_normalized | TF-IDF attacked test normalized | paragraph_shuffle | 0.6386 | 0.0562 | 0.9426 | 0.9686 | 0.9554 | 0.9430 | 25 | 47 | 0.9906 | 0.9946 | 0.0000 | 0.0000 | 0.0000 |
| tfidf_attacked_normalized | TF-IDF attacked test normalized | punctuation_noise | 0.6386 | 0.0494 | 0.9414 | 0.9723 | 0.9566 | 0.9446 | 22 | 48 | 0.9905 | 0.9945 | -0.0011 | 0.0012 | -0.0067 |
| tfidf_attacked_normalized | TF-IDF attacked test normalized | spelling_noise | 0.6386 | 0.0584 | 0.9438 | 0.9675 | 0.9555 | 0.9430 | 26 | 46 | 0.9902 | 0.9943 | -0.0001 | -0.0012 | 0.0022 |
| tfidf_attacked_normalized | TF-IDF attacked test normalized | unicode_whitespace_noise | 0.6386 | 0.0562 | 0.9426 | 0.9686 | 0.9554 | 0.9430 | 25 | 47 | 0.9907 | 0.9946 | 0.0000 | 0.0000 | 0.0000 |
| tfidf_attacked_raw | TF-IDF attacked test raw | clean | 0.6386 | 0.0562 | 0.9426 | 0.9686 | 0.9554 | 0.9430 | 25 | 47 | 0.9907 | 0.9946 | 0.0000 | 0.0000 | 0.0000 |
| tfidf_attacked_raw | TF-IDF attacked test raw | paragraph_shuffle | 0.6386 | 0.0562 | 0.9426 | 0.9686 | 0.9554 | 0.9430 | 25 | 47 | 0.9906 | 0.9946 | 0.0000 | 0.0000 | 0.0000 |
| tfidf_attacked_raw | TF-IDF attacked test raw | punctuation_noise | 0.6386 | 0.0494 | 0.9414 | 0.9723 | 0.9566 | 0.9446 | 22 | 48 | 0.9905 | 0.9945 | -0.0011 | 0.0012 | -0.0067 |
| tfidf_attacked_raw | TF-IDF attacked test raw | spelling_noise | 0.6386 | 0.0584 | 0.9438 | 0.9675 | 0.9555 | 0.9430 | 26 | 46 | 0.9902 | 0.9943 | -0.0001 | -0.0012 | 0.0022 |
| tfidf_attacked_raw | TF-IDF attacked test raw | unicode_whitespace_noise | 0.6386 | 0.0449 | 0.9377 | 0.9746 | 0.9558 | 0.9438 | 20 | 51 | 0.9903 | 0.9944 | -0.0004 | 0.0049 | -0.0112 |
