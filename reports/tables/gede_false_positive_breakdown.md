| run_id | label | group_column | group_value | negative_total | false_positives | group_fpr |
| --- | --- | --- | --- | --- | --- | --- |
| embedding_logreg | Embeddings + Logistic Regression | attack | llm_rewrite_human | 178 | 14 | 0.0787 |
| embedding_logreg | Embeddings + Logistic Regression | attack | llm_improve_human | 178 | 4 | 0.0225 |
| embedding_logreg | Embeddings + Logistic Regression | attack | clean | 89 | 3 | 0.0337 |
| embedding_logreg | Embeddings + Logistic Regression | contribution_level | Rewrite-Human | 178 | 14 | 0.0787 |
| embedding_logreg | Embeddings + Logistic Regression | contribution_level | Improved-Human | 178 | 4 | 0.0225 |
| embedding_logreg | Embeddings + Logistic Regression | contribution_level | Human | 89 | 3 | 0.0337 |
| embedding_logreg | Embeddings + Logistic Regression | dataset | persuade | 125 | 18 | 0.1440 |
| embedding_logreg | Embeddings + Logistic Regression | dataset | BAWE | 320 | 3 | 0.0094 |
| embedding_logreg | Embeddings + Logistic Regression | generator | meta-llama/Llama-3.3-70B-Instruct | 178 | 10 | 0.0562 |
| embedding_logreg | Embeddings + Logistic Regression | generator | gpt-4o-mini-2024-07-18 | 178 | 8 | 0.0449 |
| embedding_logreg | Embeddings + Logistic Regression | generator | human | 89 | 3 | 0.0337 |
| main_rewrite_negative | Main: Rewrite-Human negative | attack | llm_rewrite_human | 178 | 21 | 0.1180 |
| main_rewrite_negative | Main: Rewrite-Human negative | attack | llm_improve_human | 178 | 4 | 0.0225 |
| main_rewrite_negative | Main: Rewrite-Human negative | attack | clean | 89 | 0 | 0.0000 |
| main_rewrite_negative | Main: Rewrite-Human negative | contribution_level | Rewrite-Human | 178 | 21 | 0.1180 |
| main_rewrite_negative | Main: Rewrite-Human negative | contribution_level | Improved-Human | 178 | 4 | 0.0225 |
| main_rewrite_negative | Main: Rewrite-Human negative | contribution_level | Human | 89 | 0 | 0.0000 |
| main_rewrite_negative | Main: Rewrite-Human negative | dataset | persuade | 125 | 20 | 0.1600 |
| main_rewrite_negative | Main: Rewrite-Human negative | dataset | BAWE | 320 | 5 | 0.0156 |
| main_rewrite_negative | Main: Rewrite-Human negative | generator | meta-llama/Llama-3.3-70B-Instruct | 178 | 14 | 0.0787 |
| main_rewrite_negative | Main: Rewrite-Human negative | generator | gpt-4o-mini-2024-07-18 | 178 | 11 | 0.0618 |
| main_rewrite_negative | Main: Rewrite-Human negative | generator | human | 89 | 0 | 0.0000 |
| no_rewrite_human | Exclude Rewrite-Human | attack | llm_improve_human | 178 | 15 | 0.0843 |
| no_rewrite_human | Exclude Rewrite-Human | attack | clean | 89 | 1 | 0.0112 |
| no_rewrite_human | Exclude Rewrite-Human | contribution_level | Improved-Human | 178 | 15 | 0.0843 |
| no_rewrite_human | Exclude Rewrite-Human | contribution_level | Human | 89 | 1 | 0.0112 |
| no_rewrite_human | Exclude Rewrite-Human | dataset | persuade | 75 | 9 | 0.1200 |
| no_rewrite_human | Exclude Rewrite-Human | dataset | BAWE | 192 | 7 | 0.0365 |
| no_rewrite_human | Exclude Rewrite-Human | generator | gpt-4o-mini-2024-07-18 | 89 | 8 | 0.0899 |
| no_rewrite_human | Exclude Rewrite-Human | generator | meta-llama/Llama-3.3-70B-Instruct | 89 | 7 | 0.0787 |
| no_rewrite_human | Exclude Rewrite-Human | generator | human | 89 | 1 | 0.0112 |
| rewrite_positive | Rewrite-Human positive | attack | llm_improve_human | 178 | 14 | 0.0787 |
| rewrite_positive | Rewrite-Human positive | attack | clean | 89 | 0 | 0.0000 |
| rewrite_positive | Rewrite-Human positive | contribution_level | Improved-Human | 178 | 14 | 0.0787 |
| rewrite_positive | Rewrite-Human positive | contribution_level | Human | 89 | 0 | 0.0000 |
| rewrite_positive | Rewrite-Human positive | dataset | BAWE | 192 | 8 | 0.0417 |
| rewrite_positive | Rewrite-Human positive | dataset | persuade | 75 | 6 | 0.0800 |
| rewrite_positive | Rewrite-Human positive | generator | gpt-4o-mini-2024-07-18 | 89 | 8 | 0.0899 |
| rewrite_positive | Rewrite-Human positive | generator | meta-llama/Llama-3.3-70B-Instruct | 89 | 6 | 0.0674 |
| rewrite_positive | Rewrite-Human positive | generator | human | 89 | 0 | 0.0000 |
