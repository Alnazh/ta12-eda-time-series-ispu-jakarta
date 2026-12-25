import warnings

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.tsa.stattools import adfuller

warnings.filterwarnings("ignore")
FILE_CSV = "ispu_dki2.csv"
NAMA_BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
WARNA = {"harian": "#7fa8d1", "mingguan": "#f28e2b", "bulanan": "#c0392b",
         "rolling_mean": "#2e8b57", "rolling_std": "#8e44ad", "asli": "#1f4e79"}

st.set_page_config(page_title="EDA Time Series ISPU PM10 Jakarta", layout="wide")
st.title("EDA Time Series: ISPU PM10 Jakarta (DKI2 Kelapa Gading)")
st.caption("Nilai pm10 adalah nilai indeks ISPU, bukan konsentrasi dalam µg/m³. "
           "Sumber data: Kaggle, Air Quality Index in Jakarta (Satu Data Jakarta).")


@st.cache_data
def muat_data():
    df = pd.read_csv(FILE_CSV)
    df["tanggal"] = pd.to_datetime(df["tanggal"], format="%Y-%m-%d")
    return df.set_index("tanggal").sort_index()


df = muat_data()

# ---------------------------------------------------------------- pengaturan
st.sidebar.header("Pengaturan")
tahun_awal, tahun_akhir = st.sidebar.slider("Rentang tahun analisis", 2011, 2021, (2011, 2021))
metode = st.sidebar.radio("Metode imputasi", ["Interpolasi linear (waktu)", "Forward fill"])
window = st.sidebar.slider("Window rolling (bulan)", 3, 24, 12)
st.sidebar.info("Bawaan (2011 sampai 2021, interpolasi linear, window 12) sama dengan angka pada laporan dan notebook.")

seri_mentah = df.loc[f"{tahun_awal}-01-01":f"{tahun_akhir}-12-31", "pm10"].asfreq("D")
kosong = seri_mentah.isna()
if metode.startswith("Interpolasi"):
    seri = seri_mentah.interpolate(method="time", limit_direction="both")
else:
    seri = seri_mentah.ffill().bfill()
mingguan = seri.resample("W").mean()
bulanan = seri.resample("MS").mean()

tab1, tab2, tab3, tab4 = st.tabs(["Part 1: Setup dan Cleaning", "Part 2: Visual Inspection",
                                  "Part 3: Decomposition", "Part 4: Health Check"])

# ---------------------------------------------------------------- Part 1
with tab1:
    semua = pd.date_range(df.index.min(), df.index.max(), freq="D")
    hilang = semua.difference(df.index)
    c = st.columns(4)
    c[0].metric("Baris pada file", f"{len(df):,}".replace(",", "."))
    c[1].metric("Tanggal hilang (seluruh file)", len(hilang))
    c[2].metric("Hari dianalisis", f"{len(seri_mentah):,}".replace(",", "."))
    c[3].metric("Hari kosong (NaN)", f"{int(kosong.sum())} ({kosong.mean():.2%})")
    st.write("Tanggal yang hilang per tahun pada seluruh file:")
    st.dataframe(hilang.year.value_counts().sort_index().rename("jumlah"), width=250)
    st.write("Seluruh tahun 2022 tidak tercatat, sehingga analisis dibatasi pada 2011 sampai 2021 dan tahun 2022 tidak ditambal.")
    id_deret = (kosong != kosong.shift()).cumsum()
    deret = (pd.DataFrame({"tanggal": seri_mentah.index, "id": id_deret.values})[kosong.values]
             .groupby("id")["tanggal"].agg(awal="min", akhir="max", panjang_hari="count")
             .reset_index(drop=True).sort_values("panjang_hari", ascending=False))
    st.write("Lima deret kosong terpanjang:")
    st.dataframe(deret.head(5), hide_index=True)
    st.write("Statistik sebelum dan sesudah imputasi:")
    st.dataframe(pd.DataFrame({"Sebelum": seri_mentah.agg(["mean", "std", "min", "max"]),
                               "Sesudah": seri.agg(["mean", "std", "min", "max"])}).round(2))
    if len(deret):
        t = deret.iloc[0]
        a, b = t["awal"] - pd.Timedelta(days=10), t["akhir"] + pd.Timedelta(days=10)
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(seri.loc[a:b], color="#e67e22", marker="o", ms=4, ls="--", label="Setelah imputasi")
        ax.plot(seri_mentah.loc[a:b], color=WARNA["asli"], marker="o", ms=5, label="Data asli")
        ax.set_title(f"Deret kosong terpanjang ({int(t['panjang_hari'])} hari)")
        ax.set_ylabel("ISPU PM10"); ax.legend(); fig.autofmt_xdate()
        st.pyplot(fig)

# ---------------------------------------------------------------- Part 2
with tab2:
    fig, ax = plt.subplots(figsize=(11, 4))
    ax.plot(seri, color=WARNA["harian"], lw=0.8)
    ax.axhline(50, color="gray", ls="--", lw=1, label="Batas atas kategori BAIK (50)")
    ax.set_title("Nilai ISPU PM10 harian"); ax.set_ylabel("ISPU PM10"); ax.legend()
    st.pyplot(fig)
    c = st.columns(3)
    c[0].metric("Hari di atas 50", f"{(seri > 50).mean():.1%}")
    c[1].metric("Titik mingguan", len(mingguan))
    c[2].metric("Titik bulanan", len(bulanan))
    fig, ax = plt.subplots(figsize=(11, 4))
    ax.plot(seri, color=WARNA["harian"], lw=0.6, alpha=0.6, label="Harian")
    ax.plot(mingguan, color=WARNA["mingguan"], lw=1.2, label="Rata-rata mingguan")
    ax.plot(bulanan, color=WARNA["bulanan"], lw=2.2, label="Rata-rata bulanan")
    ax.set_title("Perbandingan harian, mingguan, dan bulanan"); ax.set_ylabel("ISPU PM10"); ax.legend(ncol=3)
    st.pyplot(fig)
    profil = seri.groupby(seri.index.month).mean()
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.bar(NAMA_BULAN, profil.values, color=WARNA["bulanan"], alpha=0.85)
    ax.axhline(50, color="gray", ls="--", lw=1)
    ax.set_title("Rata-rata ISPU PM10 per bulan kalender"); ax.set_ylabel("ISPU PM10")
    st.pyplot(fig)
    st.write(f"Bulan dengan rata-rata di atas 50: {int((bulanan > 50).sum())} dari {len(bulanan)} ({(bulanan > 50).mean():.1%})")

# ---------------------------------------------------------------- Part 3
with tab3:
    if len(bulanan) < 24:
        st.warning("Dekomposisi dengan period 12 butuh minimal 24 titik bulanan. Perlebar rentang tahun.")
    else:
        dek = seasonal_decompose(bulanan, model="additive", period=12)
        fig, axes = plt.subplots(4, 1, figsize=(11, 9), sharex=True)
        for ax, (nm, dt, wr) in zip(axes, [("Observed", dek.observed, WARNA["bulanan"]),
                                           ("Trend", dek.trend, WARNA["rolling_mean"]),
                                           ("Seasonal", dek.seasonal, WARNA["mingguan"]),
                                           ("Residual", dek.resid, WARNA["rolling_std"])]):
            ax.plot(dt, color=wr, lw=1.6); ax.set_ylabel(nm)
        axes[3].axhline(0, color="gray", lw=1)
        fig.tight_layout()
        st.pyplot(fig)
        musiman = dek.seasonal.groupby(dek.seasonal.index.month).first()
        musiman.index = NAMA_BULAN
        trend, resid = dek.trend.dropna(), dek.resid.dropna()
        c = st.columns(3)
        c[0].metric("Selisih musiman tertinggi dan terendah", f"{musiman.max() - musiman.min():.2f}")
        c[1].metric("Rasio varians musiman", f"{dek.seasonal.var() / bulanan.var():.1%}")
        c[2].metric("Simpangan baku residual", f"{resid.std():.2f}")
        st.write("Komponen musiman per bulan:")
        st.dataframe(musiman.round(2).to_frame("musiman").T)
        st.write(f"Trend: awal {trend.iloc[0]:.2f}, akhir {trend.iloc[-1]:.2f}, "
                 f"terendah {trend.min():.2f} ({trend.idxmin():%b %Y}), tertinggi {trend.max():.2f} ({trend.idxmax():%b %Y}).")

# ---------------------------------------------------------------- Part 4
with tab4:
    rm = bulanan.rolling(window=window).mean()
    rs = bulanan.rolling(window=window).std()
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(bulanan, color=WARNA["harian"], lw=1.5, label="Data bulanan asli")
    ax.plot(rm, color=WARNA["rolling_mean"], lw=2.4, label=f"Rolling mean ({window} bulan)")
    ax.plot(rs, color=WARNA["rolling_std"], lw=2, ls="--", label=f"Rolling std ({window} bulan)")
    ax.set_ylim(0, 90); ax.set_ylabel("ISPU PM10"); ax.legend(ncol=3, loc="upper center")
    st.pyplot(fig)

    def uji(deret, nama):
        h = adfuller(deret.dropna(), autolag="AIC")
        return {"Deret": nama, "Statistik ADF": round(h[0], 4), "p-value": round(h[1], 4), "Lag": h[2],
                "Observasi": h[3], "Kritis 1%": round(h[4]["1%"], 4), "Kritis 5%": round(h[4]["5%"], 4),
                "Kritis 10%": round(h[4]["10%"], 4),
                "Kesimpulan (alpha 5%)": "Stasioner" if h[1] < 0.05 else "Belum stasioner"}
    if len(bulanan) >= 24:
        st.write("Uji Augmented Dickey-Fuller (H0: data tidak stasioner):")
        st.dataframe(pd.DataFrame([uji(bulanan, "Bulanan"), uji(bulanan.diff(), "Bulanan, differencing 1x"),
                                   uji(seri, "Harian")]).set_index("Deret"))
    else:
        st.warning("Uji ADF bulanan butuh lebih banyak data. Perlebar rentang tahun.")
