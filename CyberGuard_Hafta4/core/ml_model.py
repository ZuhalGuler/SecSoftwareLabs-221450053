"""CyberGuard Hafta 4: Veri sızıntısı önlenmiş ikili saldırı sınıflandırması."""

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeClassifier

# Bu alanlar model girdisi olamaz; label tahmin edilecek sonuçtur.
DROP_COLUMNS = ["id", "label", "attack_cat"]
CATEGORICAL_COLUMNS = ["proto", "service", "state"]


def split_features_target(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """X: trafik özellikleri, y: normal(0) / saldırı(1) etiketi."""
    if df.empty or not set(DROP_COLUMNS + CATEGORICAL_COLUMNS).issubset(df.columns):
        raise ValueError("Veri boş veya gerekli sütunlar eksik.")
    if df["label"].isna().any() or not df["label"].isin([0, 1]).all():
        raise ValueError("label değerleri 0 veya 1 olmalıdır.")
    X = df.drop(columns=DROP_COLUMNS).copy()
    y = df["label"].astype(int).copy()
    return X, y


def build_pipeline(X_train: pd.DataFrame, classifier=None) -> Pipeline:
    """Sayısal ve kategorik ön işlemeyi sınıflandırıcıya bağlar.

    classifier verilmezse Hafta 4'teki karar ağacı kullanılır.
    """
    numeric_columns = [
        name for name in X_train.columns if name not in CATEGORICAL_COLUMNS
    ]
    if not numeric_columns or not set(CATEGORICAL_COLUMNS).issubset(X_train.columns):
        raise ValueError("Model için gerekli sayısal/kategorik alanlar eksik.")
    preprocessor = ColumnTransformer([
        ("numeric", SimpleImputer(strategy="median"), numeric_columns),
        ("category", Pipeline([
            ("fill", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]), CATEGORICAL_COLUMNS),
    ])
    if classifier is None:
        classifier = DecisionTreeClassifier(max_depth=10, random_state=42)
    return Pipeline([
        ("preprocess", preprocessor),
        ("classifier", classifier),
    ])


def train_model(train_df: pd.DataFrame) -> Pipeline:
    """Öğrenme işlemi yalnızca TRAINING-SET üzerinde gerçekleşir."""
    X_train, y_train = split_features_target(train_df)
    pipeline = build_pipeline(X_train)
    pipeline.fit(X_train, y_train)
    return pipeline


def train_random_forest(
    train_df: pd.DataFrame,
    max_depth: int | None = 10,
    random_state: int = 42,
    n_estimators: int = 100,
) -> Pipeline:
    """Random Forest'ı yalnızca TRAINING-SET üzerinde eğitir.

    max_depth: her ağacın en fazla derinliği (None = sınırsız).
    random_state: örnekleme ve özellik seçimindeki rastgeleliğin tohumu.
    """
    X_train, y_train = split_features_target(train_df)
    random_forest = RandomForestClassifier(
        n_estimators=n_estimators,
        max_depth=max_depth,
        random_state=random_state,
        n_jobs=-1,
    )
    pipeline = build_pipeline(X_train, random_forest)
    pipeline.fit(X_train, y_train)
    return pipeline


def predict_labels(pipeline: Pipeline, df: pd.DataFrame):
    """Eğitilmiş modelle yeni kayıtların etiketlerini tahmin eder."""
    X, _ = split_features_target(df)
    expected = list(pipeline.feature_names_in_)
    if set(expected) != set(X.columns):
        raise ValueError("Eğitim ve test özellik sütunları uyuşmuyor.")
    return pipeline.predict(X[expected])


def calculate_metrics(y_true, y_pred) -> dict:
    """Pozitif sınıf=1 (saldırı). Matris: [[TN, FP], [FN, TP]]."""
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=[0, 1]).tolist(),
        "classification_report": classification_report(
            y_true,
            y_pred,
            labels=[0, 1],
            target_names=["Normal", "Saldırı"],
            zero_division=0,
        ),
    }


def evaluate_model(pipeline: Pipeline, test_df: pd.DataFrame) -> dict:
    """TESTING-SET'te öğrenme yapılmaz; yalnızca tahmin ve ölçüm yapılır."""
    _, y_test = split_features_target(test_df)
    y_pred = predict_labels(pipeline, test_df)
    return calculate_metrics(y_test, y_pred)