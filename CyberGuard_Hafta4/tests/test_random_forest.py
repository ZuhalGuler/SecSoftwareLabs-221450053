"""Random Forest eğitimi, parametreleri ve arayüz butonu için testler."""
from pathlib import Path

import pandas as pd
import pytest
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from streamlit.testing.v1 import AppTest

from core.ml_model import (
    evaluate_model, predict_labels, train_model, train_random_forest,
)

PAGE = Path(__file__).resolve().parent.parent / "pages" / "makine_ogrenmesi.py"


def small_df(n=60):
    return pd.DataFrame({
        "id": range(1, n + 1),
        "proto": ["tcp", "udp"] * (n // 2),
        "service": ["http", "dns"] * (n // 2),
        "state": ["FIN", "CON"] * (n // 2),
        "dur": [0.1 + i / 100 for i in range(n)],
        "sbytes": [100 + i if i % 2 == 0 else 1200 + i for i in range(n)],
        "attack_cat": ["Normal", "Generic"] * (n // 2),
        "label": [0, 1] * (n // 2),
    })


def test_random_forest_trains_and_classifies():
    data = small_df()
    model = train_random_forest(data, n_estimators=10)
    assert isinstance(model.named_steps["classifier"], RandomForestClassifier)
    assert set(predict_labels(model, data)).issubset({0, 1})
    assert evaluate_model(model, data)["accuracy"] > 0.9


@pytest.mark.parametrize("depth", [1, 3, None])
def test_max_depth_is_applied(depth):
    model = train_random_forest(small_df(), max_depth=depth, n_estimators=5)
    forest = model.named_steps["classifier"]
    assert forest.max_depth == depth
    if depth is not None:
        assert max(tree.get_depth() for tree in forest.estimators_) <= depth


def test_same_random_state_gives_same_model():
    data = small_df()
    a = train_random_forest(data, random_state=7, n_estimators=5)
    b = train_random_forest(data, random_state=7, n_estimators=5)
    assert a.named_steps["classifier"].random_state == 7
    assert list(a.named_steps["classifier"].feature_importances_) == list(
        b.named_steps["classifier"].feature_importances_
    )


def test_decision_tree_is_unchanged():
    tree = train_model(small_df()).named_steps["classifier"]
    assert isinstance(tree, DecisionTreeClassifier)
    assert (tree.max_depth, tree.random_state) == (10, 42)


@pytest.fixture
def page(monkeypatch):
    """Sayfayı küçük veriyle açar; gerçek CSV'ler okunmaz."""
    import streamlit as st
    st.cache_data.clear()
    monkeypatch.setattr("core.data_loader.load_training_data", small_df)
    monkeypatch.setattr("core.data_loader.load_testing_data", small_df)
    yield AppTest.from_file(str(PAGE), default_timeout=60).run()
    st.cache_data.clear()


def test_random_forest_button_records_trials(page):
    page.slider(key="rf_max_depth").set_value(5)
    page.number_input(key="rf_random_state").set_value(7)
    page.button(key="rf_train").click().run()
    assert not page.exception
    page.slider(key="rf_max_depth").set_value(15)
    page.button(key="rf_train").click().run()
    assert not page.exception

    forest = page.session_state["week4_model"].named_steps["classifier"]
    assert isinstance(forest, RandomForestClassifier)
    assert (forest.max_depth, forest.random_state) == (15, 7)
    trials = page.session_state["week4_trials"]
    assert [t["max_depth"] for t in trials] == ["5", "15"]


def test_unlimited_depth_and_decision_tree_buttons(page):
    page.checkbox(key="rf_unlimited").check()
    page.button(key="rf_train").click().run()
    assert not page.exception
    assert page.session_state["week4_model"].named_steps["classifier"].max_depth is None

    page.button(key="dt_train").click().run()
    assert not page.exception
    assert isinstance(
        page.session_state["week4_model"].named_steps["classifier"],
        DecisionTreeClassifier,
    )
    assert len(page.session_state["week4_trials"]) == 2
