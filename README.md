# Обнаружение ИИ-сгенерированного академического текста

Используется корпус [GEDE](https://github.com/lukasgehring/Assessing-LLM-Text-Detection-in-Educational-Contexts) на срезе BAWE и PERSUADE без AAE. Основные модели:

- TF-IDF word/char n-grams + Logistic Regression;
- SentenceTransformer embeddings + Logistic Regression.

Все эксперименты были проведены на MacBook Pro M1 Pro 16GB RAM.

## Структура

```text
src/                 скрипты подготовки данных, обучения, атак, оценки и отчетов
configs/             JSON-конфиги запусков
data/raw/            локальные исходные данные, не коммитятся
data/interim/        промежуточные файлы, не коммитятся
data/processed/      подготовленные CSV, не коммитятся
experiments/         сохраненные модели, predictions, metrics, thresholds
reports/tables/      таблицы для ВКР
reports/figures/     графики для ВКР
tests/               минимальные тесты атак
```

## Требования

Проверенный базовый прогон не требует GPU. Для TF-IDF baseline достаточно CPU и зависимостей из `requirements.txt`.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
```

Для embedding baseline дополнительно нужны `sentence-transformers` и доступ к модели `sentence-transformers/all-MiniLM-L6-v2`:

```bash
python3 -m pip install -r requirements-embedding.txt
```

Если модель эмбеддингов еще не закеширована локально, первый запуск скачает ее из Hugging Face.

## Быстрая проверка кода

Перед основными экспериментами можно проверить генераторы атак и toy baseline:

```bash
python3 -m pytest tests
python3 -m src.train_tfidf_logreg --config configs/baseline_tfidf_logreg_toy.json
```

Toy-запуск сохраняет артефакты в `experiments/baseline_tfidf_logreg_toy/`.

## Подготовка GEDE

Скачать исходный репозиторий авторов в `data/raw/`:

```bash
git clone https://github.com/lukasgehring/Assessing-LLM-Text-Detection-in-Educational-Contexts data/raw/gede_repo
```

Подготовка бинарный CSV:

```bash
python3 -m src.prepare_gede \
  --database data/raw/gede_repo/database/database.db.zip \
  --output data/processed/gede_binary.csv \
  --include-datasets BAWE,persuade
```

Ожидаемый контрольный вывод для BAWE+PERSUADE без AAE:

```text
Saved 7681 rows to data/processed/gede_binary.csv
Rows by label:
0    2570
1    5111
```

## Основной TF-IDF baseline

```bash
python3 -m src.train_tfidf_logreg --config configs/baseline_tfidf_logreg.json
```

Артефакты сохраняются в:

```text
experiments/baseline_tfidf_logreg_gede/
  config.json
  metrics.json
  thresholds.csv
  predictions_validation.csv
  predictions_test.csv
  model.joblib
```

Контрольные значения для test при пороге, выбранном на validation под `target_fpr=0.03`:

| Метрика | Значение |
|---|---:|
| Accuracy | 0.9430 |
| Precision | 0.9686 |
| Recall | 0.9426 |
| F1 | 0.9554 |
| FPR | 0.0562 |
| ROC-AUC | 0.9907 |
| PR-AUC | 0.9946 |

Split фиксируется `seed=42`, разбиение идет по `question_id`, для минимизации расхождения при проверке экспериментов.

## Эксперименты с границей Rewrite-Human

Создать два производных CSV:

```bash
python3 -m src.prepare_rewrite_human_variants \
  --input data/processed/gede_binary.csv \
  --rewrite-positive-output data/processed/gede_binary_rewrite_positive.csv \
  --no-rewrite-output data/processed/gede_binary_no_rewrite_human.csv
```

Запустить sensitivity baseline:

```bash
python3 -m src.train_tfidf_logreg --config configs/baseline_tfidf_logreg_gede_rewrite_positive.json
python3 -m src.train_tfidf_logreg --config configs/baseline_tfidf_logreg_gede_no_rewrite_human.json
```

Ожидаемые директории:

```text
experiments/baseline_tfidf_logreg_gede_rewrite_positive/
experiments/baseline_tfidf_logreg_gede_no_rewrite_human/
```

## Простые атакующие преобразования

Robustness-набор строится из test predictions основного TF-IDF запуска. Поэтому сначала должен существовать файл:

```text
experiments/baseline_tfidf_logreg_gede/predictions_test.csv
```

Генерация clean + attacked test:

```bash
python3 -m src.generate_attacks --config configs/attacks_gede_test.json
```

Ожидаемый файл:

```text
data/processed/gede_test_attacked.csv
```

Оценка TF-IDF модели на атакованных данных:

```bash
python3 -m src.evaluate_saved_model --config configs/evaluate_gede_attacked_tfidf.json
python3 -m src.evaluate_saved_model --config configs/evaluate_gede_attacked_tfidf_normalized.json
```

Первый запуск оценивает raw attacked input, второй дополнительно применяет Unicode/whitespace normalization перед инференсом.

## Embedding baseline

После установки `requirements-embedding.txt`:

```bash
python3 -m src.train_embedding_logreg --config configs/baseline_embedding_logreg_gede.json
```

Артефакты сохраняются в:

```text
experiments/baseline_embedding_logreg_gede/
```

Оценка embedding baseline на атакованных данных:

```bash
python3 -m src.evaluate_embedding_model --config configs/evaluate_gede_attacked_embedding.json
```

## Таблицы и графики

```bash
python3 -m src.make_tables --config configs/make_tables_gede.json
```

Основные outputs:

```text
reports/tables/gede_baseline_summary.{csv,md}
reports/tables/gede_threshold_tradeoff.{csv,md}
reports/tables/gede_false_positive_breakdown.{csv,md}
reports/tables/gede_robustness_by_attack.{csv,md}
reports/tables/gede_normalization_ablation.{csv,md}
```

Для анализа ошибок TF-IDF модели:

```bash
python3 -m src.analyze_tfidf_errors --config configs/analyze_tfidf_errors_gede.json
```

Outputs:

```text
reports/tables/tfidf_top_features.{csv,md}
reports/tables/tfidf_error_contributions.{csv,md}
reports/tables/tfidf_false_positive_examples.{csv,md}
reports/tables/tfidf_false_negative_examples.{csv,md}
reports/tables/tfidf_calibration_bins.{csv,md}
reports/tables/tfidf_error_breakdown_by_group.{csv,md}
reports/tables/tfidf_error_analysis_summary.json
```

Графики строятся из сохраненных predictions и metrics:

```bash
python3 -m src.make_figures --config configs/make_figures_gede.json
```

Outputs:

```text
reports/figures/gede_roc_curve.png
reports/figures/gede_pr_curve.png
reports/figures/gede_reliability_diagram.png
reports/figures/tfidf_logreg_score_distribution.png
reports/figures/tfidf_logreg_confusion_matrix.png
reports/figures/embedding_logreg_score_distribution.png
reports/figures/embedding_logreg_confusion_matrix.png
reports/figures/gede_robustness_f1_by_attack.png
reports/figures/gede_robustness_recall_by_attack.png
```

## Полный порядок воспроизведения

```bash
python3 -m pytest tests

python3 -m src.prepare_gede \
  --database data/raw/gede_repo/database/database.db.zip \
  --output data/processed/gede_binary.csv \
  --include-datasets BAWE,persuade

python3 -m src.train_tfidf_logreg --config configs/baseline_tfidf_logreg.json

python3 -m src.prepare_rewrite_human_variants \
  --input data/processed/gede_binary.csv \
  --rewrite-positive-output data/processed/gede_binary_rewrite_positive.csv \
  --no-rewrite-output data/processed/gede_binary_no_rewrite_human.csv

python3 -m src.train_tfidf_logreg --config configs/baseline_tfidf_logreg_gede_rewrite_positive.json
python3 -m src.train_tfidf_logreg --config configs/baseline_tfidf_logreg_gede_no_rewrite_human.json

python3 -m src.generate_attacks --config configs/attacks_gede_test.json
python3 -m src.evaluate_saved_model --config configs/evaluate_gede_attacked_tfidf.json
python3 -m src.evaluate_saved_model --config configs/evaluate_gede_attacked_tfidf_normalized.json

python3 -m pip install -r requirements-embedding.txt
python3 -m src.train_embedding_logreg --config configs/baseline_embedding_logreg_gede.json
python3 -m src.evaluate_embedding_model --config configs/evaluate_gede_attacked_embedding.json

python3 -m src.make_tables --config configs/make_tables_gede.json
python3 -m src.analyze_tfidf_errors --config configs/analyze_tfidf_errors_gede.json
python3 -m src.make_figures --config configs/make_figures_gede.json
```

## Проверка воспроизводимости

Минимальный набор файлов, который нужно сравнить с уже сохраненными артефактами:

```text
experiments/baseline_tfidf_logreg_gede/metrics.json
experiments/baseline_tfidf_logreg_gede/thresholds.csv
experiments/baseline_tfidf_logreg_gede/predictions_test.csv
reports/tables/gede_baseline_summary.csv
reports/tables/gede_robustness_by_attack.csv
```

