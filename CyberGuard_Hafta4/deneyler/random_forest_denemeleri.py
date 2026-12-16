"""Random Forest denemeleri: max_depth ve random_state tek tek değiştirilir.

Proje klasöründen çalıştırma:  python -m deneyler.random_forest_denemeleri
Sonuçlar ekrana ve deneyler/random_forest_sonuclari.csv dosyasına yazılır.
"""
from pathlib import Path

import pandas as pd

from core.data_loader import load_testing_data, load_training_data
from core.ml_model import evaluate_model, train_model, train_random_forest

OUTPUT = Path(__file__).resolve().parent / "random_forest_sonuclari.csv"
DEPTHS = [3, 5, 10, 15, 20, None]   # random_state=42 sabit
STATES = [0, 7, 42, 123, 2024]      # max_depth=10 sabit


def make_row(experiment, depth, state, model, train_df, test_df):
    train_accuracy = evaluate_model(model, train_df)["accuracy"]
    result = evaluate_model(model, test_df)
    (tn, fp), (fn, tp) = result["confusion_matrix"]
    row = {
        "deneme": experiment,
        "max_depth": "None" if depth is None else depth,
        "random_state": state,
        "egitim_accuracy": round(train_accuracy, 4),
        "test_accuracy": round(result["accuracy"], 4),
        "precision": round(result["precision"], 4),
        "recall": round(result["recall"], 4),
        "f1": round(result["f1"], 4),
        "FP": fp,
        "FN": fn,
    }
    print(row, flush=True)
    return row


def main():
    train_df, test_df = load_training_data(), load_testing_data()
    rows = [make_row(
        "decision_tree", 10, 42, train_model(train_df), train_df, test_df
    )]
    trials = [("max_depth", depth, 42) for depth in DEPTHS]
    trials += [("random_state", 10, state) for state in STATES]
    for experiment, depth, state in trials:
        model = train_random_forest(train_df, depth, state)
        rows.append(make_row(experiment, depth, state, model, train_df, test_df))
    pd.DataFrame(rows).to_csv(OUTPUT, index=False)


if __name__ == "__main__":
    main()
