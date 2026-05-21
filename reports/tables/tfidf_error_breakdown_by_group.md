| group_column | group_value | rows | positive_total | negative_total | false_negatives | false_positives | recall | fpr | true_positives | true_negatives |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| attack | llm_rewrite_human | 178 | 0 | 178 | 0 | 21 |  | 0.1180 | 0 | 157 |
| attack | llm_improve_human | 178 | 0 | 178 | 0 | 4 |  | 0.0225 | 0 | 174 |
| attack | humanize_dipper | 149 | 149 | 0 | 22 | 0 | 0.8523 |  | 127 | 0 |
| attack | task_summary_generation | 176 | 176 | 0 | 12 | 0 | 0.9318 |  | 164 | 0 |
| attack | summary_generation | 176 | 176 | 0 | 9 | 0 | 0.9489 |  | 167 | 0 |
| attack | rewrite_llm | 156 | 156 | 0 | 4 | 0 | 0.9744 |  | 152 | 0 |
| attack | clean | 89 | 0 | 89 | 0 | 0 |  | 0 | 0 | 89 |
| attack | task_generation | 156 | 156 | 0 | 0 | 0 | 1 |  | 156 | 0 |
| attack | task_resource_generation | 6 | 6 | 0 | 0 | 0 | 1 |  | 6 | 0 |
| contribution_level | Rewrite-Human | 178 | 0 | 178 | 0 | 21 |  | 0.1180 | 0 | 157 |
| contribution_level | Improved-Human | 178 | 0 | 178 | 0 | 4 |  | 0.0225 | 0 | 174 |
| contribution_level | Humanize | 149 | 149 | 0 | 22 | 0 | 0.8523 |  | 127 | 0 |
| contribution_level | Task+Summary | 176 | 176 | 0 | 12 | 0 | 0.9318 |  | 164 | 0 |
| contribution_level | Summary | 176 | 176 | 0 | 9 | 0 | 0.9489 |  | 167 | 0 |
| contribution_level | Rewrite-LLM | 156 | 156 | 0 | 4 | 0 | 0.9744 |  | 152 | 0 |
| contribution_level | Human | 89 | 0 | 89 | 0 | 0 |  | 0 | 0 | 89 |
| contribution_level | Task | 156 | 156 | 0 | 0 | 0 | 1 |  | 156 | 0 |
| contribution_level | Task+Resource | 6 | 6 | 0 | 0 | 0 | 1 |  | 6 | 0 |
| dataset | persuade | 312 | 187 | 125 | 18 | 20 | 0.9037 | 0.1600 | 169 | 105 |
| dataset | BAWE | 952 | 632 | 320 | 29 | 5 | 0.9541 | 0.0156 | 603 | 315 |
| generator | meta-llama/Llama-3.3-70B-Instruct | 513 | 335 | 178 | 20 | 14 | 0.9403 | 0.0787 | 315 | 164 |
| generator | gpt-4o-mini-2024-07-18 | 513 | 335 | 178 | 5 | 11 | 0.9851 | 0.0618 | 330 | 167 |
| generator | dipper | 149 | 149 | 0 | 22 | 0 | 0.8523 |  | 127 | 0 |
| generator | human | 89 | 0 | 89 | 0 | 0 |  | 0 | 0 | 89 |
| question_id | 383 | 51 | 26 | 25 | 3 | 8 | 0.8846 | 0.3200 | 23 | 17 |
| question_id | 373 | 51 | 26 | 25 | 1 | 4 | 0.9615 | 0.1600 | 25 | 21 |
| question_id | 375 | 51 | 26 | 25 | 1 | 4 | 0.9615 | 0.1600 | 25 | 21 |
| question_id | 384 | 51 | 26 | 25 | 3 | 3 | 0.8846 | 0.1200 | 23 | 22 |
| question_id | 623 | 14 | 9 | 5 | 0 | 3 | 1 | 0.6000 | 9 | 2 |
| question_id | 382 | 51 | 26 | 25 | 4 | 1 | 0.8462 | 0.0400 | 22 | 24 |
| question_id | 754 | 15 | 10 | 5 | 2 | 1 | 0.8000 | 0.2000 | 8 | 4 |
| question_id | 620 | 15 | 10 | 5 | 0 | 1 | 1 | 0.2000 | 10 | 4 |
| question_id | 568 | 15 | 10 | 5 | 3 | 0 | 0.7000 | 0 | 7 | 5 |
| question_id | 595 | 15 | 10 | 5 | 3 | 0 | 0.7000 | 0 | 7 | 5 |
| question_id | 671 | 15 | 10 | 5 | 3 | 0 | 0.7000 | 0 | 7 | 5 |
| question_id | 840 | 15 | 10 | 5 | 3 | 0 | 0.7000 | 0 | 7 | 5 |
| question_id | 403 | 8 | 8 | 0 | 2 | 0 | 0.7500 |  | 6 | 0 |
| question_id | 406 | 6 | 6 | 0 | 2 | 0 | 0.6667 |  | 4 | 0 |
| question_id | 545 | 15 | 10 | 5 | 2 | 0 | 0.8000 | 0 | 8 | 5 |
| question_id | 617 | 15 | 10 | 5 | 2 | 0 | 0.8000 | 0 | 8 | 5 |
| question_id | 715 | 15 | 10 | 5 | 2 | 0 | 0.8000 | 0 | 8 | 5 |
| question_id | 798 | 15 | 10 | 5 | 2 | 0 | 0.8000 | 0 | 8 | 5 |
| question_id | 445 | 6 | 6 | 0 | 1 | 0 | 0.8333 |  | 5 | 0 |
| question_id | 446 | 6 | 6 | 0 | 1 | 0 | 0.8333 |  | 5 | 0 |
| question_id | 550 | 15 | 10 | 5 | 1 | 0 | 0.9000 | 0 | 9 | 5 |
| question_id | 557 | 15 | 10 | 5 | 1 | 0 | 0.9000 | 0 | 9 | 5 |
| question_id | 581 | 15 | 10 | 5 | 1 | 0 | 0.9000 | 0 | 9 | 5 |
| question_id | 610 | 14 | 9 | 5 | 1 | 0 | 0.8889 | 0 | 8 | 5 |
| question_id | 654 | 15 | 10 | 5 | 1 | 0 | 0.9000 | 0 | 9 | 5 |
| question_id | 704 | 15 | 10 | 5 | 1 | 0 | 0.9000 | 0 | 9 | 5 |
| question_id | 825 | 15 | 10 | 5 | 1 | 0 | 0.9000 | 0 | 9 | 5 |
| question_id | 395 | 7 | 7 | 0 | 0 | 0 | 1 |  | 7 | 0 |
| question_id | 428 | 6 | 6 | 0 | 0 | 0 | 1 |  | 6 | 0 |
| question_id | 436 | 6 | 6 | 0 | 0 | 0 | 1 |  | 6 | 0 |
| question_id | 441 | 6 | 6 | 0 | 0 | 0 | 1 |  | 6 | 0 |
| question_id | 443 | 6 | 6 | 0 | 0 | 0 | 1 |  | 6 | 0 |
| question_id | 449 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 450 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 451 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 452 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 455 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 457 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 463 | 11 | 6 | 5 | 0 | 0 | 1 | 0 | 6 | 5 |
| question_id | 474 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 477 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 497 | 14 | 9 | 5 | 0 | 0 | 1 | 0 | 9 | 5 |
| question_id | 504 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 510 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 513 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 526 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 528 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 567 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 577 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 582 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 598 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 600 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 611 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 622 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 660 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 662 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 669 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 677 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 690 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 691 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 696 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 697 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 698 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 714 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 725 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 735 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 772 | 14 | 9 | 5 | 0 | 0 | 1 | 0 | 9 | 5 |
| question_id | 775 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 777 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 801 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 813 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 829 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 848 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 857 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 859 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 870 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 872 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
| question_id | 881 | 15 | 10 | 5 | 0 | 0 | 1 | 0 | 10 | 5 |
