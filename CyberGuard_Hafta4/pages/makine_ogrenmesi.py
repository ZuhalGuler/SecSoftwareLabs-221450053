"""Hafta 4: Decision Tree ve Random Forest eğitimi, ayrı test verisinde değerlendirme."""
import pandas as pd
import plotly.express as px
import streamlit as st
from core.data_loader import load_training_data, load_testing_data
from core.ml_model import (
    train_model, train_random_forest, evaluate_model, predict_labels,
)
 
st.title("🤖 Makine Öğrenmesi | Saldırı Tahmini")
st.caption("Eğitim: training-set • Değerlendirme: testing-set • İkili sınıflandırma")
st.warning(
    "id, label ve attack_cat alanları modele girdi değildir. "
    "Bu uygulama canlı IDS değil, etiketli ağ akışları üzerinde bir eğitim çalışmasıdır."
)
 
@st.cache_data(show_spinner="Eğitim ve test CSV dosyaları okunuyor...")
def get_train_test():
    return load_training_data(), load_testing_data()
 
try:
    train_df, test_df = get_train_test()
except (FileNotFoundError, ValueError, OSError) as error:
    st.error(f"Veri yükleme hatası: {error}")
    st.stop()
 
c1, c2 = st.columns(2)
c1.metric("Eğitim kayıtları", f"{len(train_df):,}")
c2.metric("Test kayıtları", f"{len(test_df):,}")


def run_training(name, train, max_depth, random_state):
    """Modeli eğitir, test verisini sınıflandırır ve denemeyi listeye ekler."""
    try:
        with st.spinner(f"{name} eğitiliyor ve değerlendiriliyor..."):
            model = train()
            result = evaluate_model(model, test_df)
    except (ValueError, TypeError, KeyError, OSError) as error:
        st.error(f"Eğitim/değerlendirme hatası: {error}")
        return
    depth_text = "Sınırsız" if max_depth is None else str(max_depth)
    st.session_state["week4_model"] = model
    st.session_state["week4_result"] = result
    st.session_state["week4_name"] = (
        f"{name} (max_depth={depth_text}, random_state={random_state})"
    )
    (tn, fp), (fn, tp) = result["confusion_matrix"]
    st.session_state.setdefault("week4_trials", []).append({
        "Model": name,
        "max_depth": depth_text,
        "random_state": random_state,
        "Accuracy": result["accuracy"],
        "Precision": result["precision"],
        "Recall": result["recall"],
        "F1-score": result["f1"],
        "FP": fp,
        "FN": fn,
    })
    st.success(f"{name} eğitildi ve test verisi sınıflandırıldı.")


tree_column, forest_column = st.columns(2)

with tree_column:
    st.subheader("Decision Tree")
    st.info("Karar ağacı derinliği 10, rastgelelik tohumu 42 olarak sabittir.")
    tree_clicked = st.button(
        "Modeli eğit ve test verisinde değerlendir", type="primary", key="dt_train"
    )

with forest_column:
    st.subheader("Random Forest")
    forest_depth = st.slider(
        "max_depth (ağaç derinliği)", 1, 30, 10, key="rf_max_depth",
        disabled=st.session_state.get("rf_unlimited", False),
    )
    if st.checkbox("Derinlik sınırı olmasın (max_depth=None)", key="rf_unlimited"):
        forest_depth = None
    forest_state = int(st.number_input(
        "random_state (rastgelelik tohumu)", min_value=0, max_value=2**31 - 1,
        value=42, step=1, key="rf_random_state",
    ))
    forest_clicked = st.button(
        "Random Forest ile eğit ve sınıflandır", type="primary", key="rf_train"
    )

if tree_clicked:
    run_training("Decision Tree", lambda: train_model(train_df), 10, 42)
if forest_clicked:
    run_training(
        "Random Forest",
        lambda: train_random_forest(train_df, forest_depth, forest_state),
        forest_depth, forest_state,
    )

if "week4_model" not in st.session_state:
    st.info("Başlamak için yukarıdaki eğitim düğmelerinden birine basın.")
    st.stop()

st.subheader("Denemeler")
st.dataframe(
    pd.DataFrame(st.session_state["week4_trials"]).style.format(
        "{:.4f}", subset=["Accuracy", "Precision", "Recall", "F1-score"]
    ),
    use_container_width=True, hide_index=True,
)
st.caption("Her eğitim bu tabloya bir satır ekler. Sayfa yenilenince tablo sıfırlanır.")
if st.button("Denemeleri temizle", key="clear_trials"):
    for key in ("week4_trials", "week4_model", "week4_result", "week4_name"):
        st.session_state.pop(key, None)
    st.rerun()

st.header(st.session_state["week4_name"])
result = st.session_state["week4_result"]
metrics = st.columns(4)
for slot, key, title in zip(
    metrics,
    ["accuracy", "precision", "recall", "f1"],
    ["Accuracy", "Precision", "Recall", "F1-score"],
):
    slot.metric(title, f"{result[key]:.4f}")
 
st.subheader("Confusion matrix")
cm = result["confusion_matrix"]
cm_table = pd.DataFrame(
    cm, index=["Gerçek: Normal", "Gerçek: Saldırı"],
    columns=["Tahmin: Normal", "Tahmin: Saldırı"],
)
figure = px.imshow(
    cm_table, text_auto=True, aspect="auto",
    labels={"x": "Tahmin", "y": "Gerçek", "color": "Kayıt sayısı"},
    color_continuous_scale="Blues",
)
st.plotly_chart(figure, use_container_width=True)
st.caption("Sağ üst: False Positive (FP). Sol alt: False Negative (FN).")
 
st.subheader("Sınıflandırma raporu")
st.code(result["classification_report"], language="text")
 
st.subheader("Test verisinden 10 örneğe tahmin")
if st.button("10 örnek tahmin et"):
    sample = test_df.sample(n=10, random_state=42).copy()
    sample["model_tahmini"] = predict_labels(
        st.session_state["week4_model"], sample
    )
    sample["tahmin_adi"] = sample["model_tahmini"].map(
        {0: "Normal", 1: "Saldırı"}
    )
    shown = ["id", "proto", "service", "label", "model_tahmini", "tahmin_adi"]
    st.dataframe(sample[shown], use_container_width=True, hide_index=True)
    st.caption("label: gerçek etiket. model_tahmini: modelin öngörüsü.")
 
st.caption(
    "Not: Resmî eğitim/test ayrımında bazı tekrarlı özellik kayıtları olabilir. "
    "Sonuçlar tüm ağlara genellenmiş gerçek dünya performansı olarak yorumlanmamalıdır."
)

