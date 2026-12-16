# CyberGuard – Hafta 4: Random Forest ile Saldırı Sınıflandırma

UNSW-NB15 ağ trafiği kayıtlarını **normal (0)** veya **saldırı (1)** olarak sınıflandıran Streamlit uygulaması. Bu sürümde karar ağacının yanına yeni bir butonla **Random Forest** eklendi.

## Çalıştırma

Python 3.12 gerekir. `CyberGuard_Hafta4` klasöründe:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

**Makine Öğrenmesi** sayfasında `max_depth` ve `random_state` seçilir, ardından **Random Forest ile eğit ve sınıflandır** butonuna basılır. Her eğitim "Denemeler" tablosuna bir satır ekler.

## Eklenenler

| Dosya | Değişiklik |
|---|---|
| `core/ml_model.py` | `train_random_forest(train_df, max_depth, random_state)` |
| `pages/makine_ogrenmesi.py` | Random Forest butonu, parametre seçimi, denemeler tablosu |
| `tests/test_random_forest.py` | Model ve buton testleri |
| `deneyler/random_forest_denemeleri.py` | Aşağıdaki denemeleri çalıştıran betik |

## Deneme sonuçları

Modeller 175.341 eğitim kaydıyla eğitildi, 82.332 test kaydıyla ölçüldü. Ormanda 100 ağaç var. FP: normal trafiğe saldırı denmesi, FN: saldırının kaçırılması.

### max_depth değişiyor (random_state = 42)

| max_depth | Eğitim acc. | Test acc. | Precision | Recall | F1 | FP | FN |
|---|---|---|---|---|---|---|---|
| 3 | 0.9214 | 0.7685 | 0.7045 | 0.9982 | 0.8260 | 18981 | 82 |
| 5 | 0.9333 | 0.8095 | 0.7430 | 1.0000 | 0.8525 | 15682 | 1 |
| 10 | 0.9402 | 0.8201 | 0.7548 | 0.9974 | 0.8593 | 14691 | 118 |
| 15 | 0.9587 | 0.8552 | 0.7955 | 0.9921 | 0.8830 | 11564 | 358 |
| 20 | 0.9779 | 0.8664 | 0.8101 | 0.9891 | 0.8907 | 10509 | 494 |
| None (sınırsız) | 0.9982 | 0.8719 | 0.8188 | 0.9853 | 0.8944 | 9882 | 668 |

### random_state değişiyor (max_depth = 10)

| random_state | Eğitim acc. | Test acc. | Precision | Recall | F1 | FP | FN |
|---|---|---|---|---|---|---|---|
| 0 | 0.9396 | 0.8192 | 0.7534 | 0.9986 | 0.8588 | 14820 | 65 |
| 7 | 0.9393 | 0.8169 | 0.7509 | 0.9989 | 0.8573 | 15024 | 52 |
| 42 | 0.9402 | 0.8201 | 0.7548 | 0.9974 | 0.8593 | 14691 | 118 |
| 123 | 0.9398 | 0.8183 | 0.7524 | 0.9985 | 0.8582 | 14894 | 67 |
| 2024 | 0.9402 | 0.8201 | 0.7543 | 0.9987 | 0.8594 | 14750 | 60 |

### Karşılaştırma: Decision Tree (max_depth = 10, random_state = 42)

| Eğitim acc. | Test acc. | Precision | Recall | F1 | FP | FN |
|---|---|---|---|---|---|---|
| 0.9461 | 0.8430 | 0.7864 | 0.9814 | 0.8732 | 12081 | 845 |

### Yorum

- `max_depth` arttıkça test doğruluğu 0.7685'ten 0.8719'a çıktı ve FP azaldı. Buna karşılık derinlik 5'ten sonra FN arttı.
- Sınırsız derinlikte eğitim doğruluğu 0.9982, test doğruluğu 0.8719. Aradaki fark modelin eğitim verisini büyük ölçüde ezberlediğini gösterir.
- `random_state` sonucu çok az etkiledi: test doğruluğu 0.8169 ile 0.8201 arasında kaldı. Bu değer başarıyı artırmak için değil, sonucun tekrarlanabilir olması için sabitlenir.
- Aynı derinlikte (10) Decision Tree daha yüksek doğruluk verdi. Random Forest, 15 ve üzeri derinlikte onu geçti.
- En iyi derinlik burada test verisine bakılarak görülüyor. Gerçek bir projede bu seçim ayrı bir doğrulama (validation) verisiyle yapılmalıdır.

Denemeleri tekrar çalıştırmak için (birkaç dakika sürer): `python -m deneyler.random_forest_denemeleri`

## Testler

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```
