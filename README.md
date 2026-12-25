# EDA Time Series - Nilai ISPU PM10 Jakarta (DKI2 Kelapa Gading)

![Python](https://img.shields.io/badge/Python-3-blue?style=flat-square&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?style=flat-square&logo=streamlit)
![Statsmodels](https://img.shields.io/badge/Statsmodels-decompose%20%26%20ADF-4C72B0?style=flat-square)

Aplikasi web berbasis Streamlit untuk mengeksplorasi **data time series nilai ISPU PM10 harian** di stasiun DKI2 Kelapa Gading, Jakarta, periode 2011 sampai 2021. Proyek ini adalah Tugas Akhir 12 (TA-12) mata kuliah Pemodelan dan Simulasi dan mengikuti empat bagian jurnal EDA: Setup dan Cleaning, Visual Inspection, Decomposition, dan Statistical Health Check.

---

## Fitur Aplikasi

- **Part 1, Setup dan Cleaning** - cek tanggal yang hilang, deret nilai kosong terpanjang, dan statistik sebelum dan sesudah imputasi
- **Part 2, Visual Inspection** - grafik harian, perbandingan harian, mingguan, dan bulanan, serta rata-rata per bulan kalender
- **Part 3, Decomposition** - dekomposisi *additive* (tren, musiman, residual) dengan period 12 bulan
- **Part 4, Health Check** - *rolling mean*, *rolling std*, dan uji ADF (bulanan, differencing satu kali, dan harian)
- **Panel Pengaturan** - rentang tahun, metode imputasi (interpolasi linear atau *forward fill*), dan window rolling

---

## Teknologi

| Komponen | Teknologi |
|---|---|
| Antarmuka web | Streamlit |
| Analisis time series | Statsmodels (`seasonal_decompose`, `adfuller`) |
| Data dan visualisasi | Pandas, Matplotlib |

---

## Dataset

Data diambil dari Kaggle, [Air Quality Index in Jakarta](https://www.kaggle.com/datasets/senadu34/air-quality-index-in-jakarta-2010-2021), yang bersumber dari Satu Data Jakarta. File yang dipakai adalah `ispu_dki2.csv` (stasiun DKI2 Kelapa Gading), kolom `tanggal` dan `pm10`.

- Nilai `pm10` adalah nilai indeks ISPU, bukan konsentrasi dalam µg/m³.
- File berisi 5.173 baris dari 1 Januari 2010 sampai 28 Februari 2025. Seluruh tahun 2022 tidak tercatat.
- Analisis memakai blok yang tidak terputus, yaitu 1 Januari 2011 sampai 31 Desember 2021 (4.018 hari). Tahun 2022 tidak ditambal agar pola musiman tidak rusak.

---

## Metode

Nilai kosong diisi dengan interpolasi linear antara dua data terdekat.

$$\hat{y}_t = y_a + (y_b - y_a)\,\frac{t - t_a}{t_b - t_a}$$

Deret bulanan dipisah menjadi tiga komponen.

$$Y_t = T_t + S_t + R_t$$

Uji ADF memakai H0 bahwa data tidak stasioner. Bila belum stasioner, dilakukan *differencing*.

$$\Delta y_t = y_t - y_{t-1}$$

---

## Hasil Utama

Pengaturan bawaan: 2011 sampai 2021, interpolasi linear, window 12 bulan.

| Temuan | Angka |
|---|---|
| Hari kosong yang ditambal | 163 hari (4,06 persen) |
| Titik data | 575 mingguan dan 132 bulanan |
| Hari dengan nilai di atas 50 | 69,4 persen |
| Selisih komponen musiman tertinggi dan terendah | 26,51 poin |
| Rasio varians komponen musiman | 58,2 persen |
| ADF deret bulanan | p-value 0,0569 (belum stasioner pada 5 persen) |
| ADF bulanan setelah differencing | p-value 0,0017 (stasioner) |

Angka diambil dari notebook dan sama dengan tampilan aplikasi pada pengaturan bawaan.

---

## Instalasi Lokal

```bash
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

Notebook `TA12_EDA_Time_Series_ISPU_Jakarta.ipynb` bisa dibuka di Jupyter atau Google Colab.

---

## Struktur Project

```
eda-time-series-ispu-jakarta/
├── app.py                                   # Aplikasi Streamlit
├── TA12_EDA_Time_Series_ISPU_Jakarta.ipynb  # Analisis dan narasi jurnal
├── ispu_dki2.csv                            # Data stasiun DKI2
├── requirements.txt                         # Daftar dependensi
├── README.md
└── .gitignore
```

---

## Cara Penggunaan

1. Buka tab Part 1 sampai Part 4 untuk mengikuti alur analisis
2. Ubah rentang tahun di panel samping untuk melihat pengaruhnya pada pola
3. Ganti metode imputasi dari interpolasi linear ke *forward fill* dan bandingkan statistiknya
4. Ubah window rolling untuk melihat kapan rata-rata dan sebaran tampak stabil
