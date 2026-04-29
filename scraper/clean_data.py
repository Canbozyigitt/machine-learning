"""
Ham CSV'leri birleştirir, temizler ve hedef değişkeni türetir.
Çıktı: data/clean/kitaplar_clean.csv
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parent.parent))
from scraper.utils import DATA_RAW, DATA_CLEAN, logger

KITAPYURDU_RAW = DATA_RAW / "kitapyurdu_raw.csv"
IDEFIX_RAW = DATA_RAW / "idefix_raw.csv"
OUT_FILE = DATA_CLEAN / "kitaplar_clean.csv"

TURKISH_STOPWORDS = {
    "ve", "ile", "bir", "bu", "şu", "o", "için", "de", "da", "ki", "mi",
    "mı", "mu", "mü", "ne", "ya", "veya", "ama", "fakat", "ancak", "çok",
    "az", "her", "hep", "hiç", "daha", "en", "gibi", "kadar", "göre",
    "olarak", "olan", "olur", "oldu", "var", "yok", "ben", "sen", "biz",
    "siz", "onlar", "kendi", "şey", "şu", "böyle", "öyle", "şimdi",
}

CATEGORY_MAPPING = {
    "Roman": "Roman",
    "Edebiyat": "Roman",
    "Tarih": "Tarih",
    "Felsefe": "Felsefe",
    "Bilim": "Bilim",
    "Cocuk": "Cocuk",
    "Çocuk": "Cocuk",
}


def normalize_text(text) -> str:
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"[^a-zçğıöşü0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    tokens = [t for t in text.split() if t not in TURKISH_STOPWORDS and len(t) > 1]
    return " ".join(tokens)


def load_raw() -> pd.DataFrame:
    frames = []

    if KITAPYURDU_RAW.exists():
        df1 = pd.read_csv(KITAPYURDU_RAW)
        df1["kaynak"] = "kitapyurdu"
        frames.append(df1)
        logger.info(f"kitapyurdu: {len(df1)} satır")

    if IDEFIX_RAW.exists():
        df2 = pd.read_csv(IDEFIX_RAW)
        df2["kaynak"] = "idefix"
        for col in ["sayfa_sayisi", "basim_yili", "dil"]:
            if col not in df2.columns:
                df2[col] = np.nan
        frames.append(df2)
        logger.info(f"idefix: {len(df2)} satır")

    if not frames:
        raise FileNotFoundError("Ham CSV bulunamadı. Önce scraper'ları çalıştırın.")

    df = pd.concat(frames, ignore_index=True)
    logger.info(f"Birleştirilmiş ham veri: {len(df)} satır")
    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    initial = len(df)

    df = df.dropna(subset=["puan", "yorum_sayisi"])
    df = df[df["puan"].between(1.0, 5.0, inclusive="both")]
    df = df[df["yorum_sayisi"] > 0]
    logger.info(f"Puan+yorum geçerli: {len(df)} (kaybedilen: {initial - len(df)})")

    df = df.dropna(subset=["baslik"])
    df["baslik"] = df["baslik"].astype(str).str.strip()
    df["yazar"] = df["yazar"].astype(str).str.strip()

    before = len(df)
    df = df.drop_duplicates(subset=["baslik", "yazar"], keep="first")
    logger.info(f"Duplike silindi: {before - len(df)} satır")

    df["kategori"] = df["kategori"].map(CATEGORY_MAPPING).fillna(df["kategori"])

    if "sayfa_sayisi" in df.columns:
        median_page = df["sayfa_sayisi"].median()
        df["sayfa_sayisi"] = df["sayfa_sayisi"].fillna(median_page)

    if "basim_yili" in df.columns:
        mode_year = df["basim_yili"].mode()
        if len(mode_year) > 0:
            df["basim_yili"] = df["basim_yili"].fillna(mode_year.iloc[0])

    df["fiyat"] = pd.to_numeric(df["fiyat"], errors="coerce")
    df["fiyat"] = df["fiyat"].fillna(df["fiyat"].median())

    df["yorum_sayisi"] = pd.to_numeric(df["yorum_sayisi"], errors="coerce").fillna(0).astype(int)

    df["aciklama"] = df["aciklama"].fillna("")
    df["aciklama_temiz"] = df["aciklama"].apply(normalize_text)
    df["baslik_temiz"] = df["baslik"].apply(normalize_text)

    for col in ["fiyat", "sayfa_sayisi"]:
        if col in df.columns:
            q1 = df[col].quantile(0.01)
            q99 = df[col].quantile(0.99)
            df[col] = df[col].clip(q1, q99)

    df["populerlik_sinifi"] = pd.qcut(
        df["yorum_sayisi"], q=5,
        labels=["Çok Düşük", "Düşük", "Orta", "Yüksek", "Çok Yüksek"],
        duplicates="drop",
    )

    df = df.reset_index(drop=True)
    df.insert(0, "kitap_id", df.index + 1)
    return df


def main():
    DATA_CLEAN.mkdir(parents=True, exist_ok=True)

    df = load_raw()
    df = clean(df)

    df.to_csv(OUT_FILE, index=False, encoding="utf-8")

    logger.info(f"Temiz veri yazıldı: {OUT_FILE}")
    logger.info(f"Final satır sayısı: {len(df)}")
    logger.info(f"Sınıf dağılımı:\n{df['populerlik_sinifi'].value_counts()}")


if __name__ == "__main__":
    main()
