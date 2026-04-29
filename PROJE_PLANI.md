# Çok Kaynaklı Web Verileriyle Kitap Popülerlik Sınıflandırma Sistemi

## 1. Proje Özeti

Goodreads ve kitapyurdu.com gibi platformlardan web scraping yöntemiyle toplanan kitap verileri (başlık, yazar, sayfa sayısı, tür, fiyat, yayınevi, açıklama) kullanılarak bir kitabın okuyucu nezdindeki popülerlik seviyesi **5 sınıfa** ayrılarak tahmin edilecektir.

**Sınıflar:**
1. Çok Düşük (1.0 – 2.5)
2. Düşük (2.5 – 3.2)
3. Orta (3.2 – 3.8)
4. Yüksek (3.8 – 4.3)
5. Çok Yüksek (4.3 – 5.0)

> Not: Sınıf eşikleri veri toplandıktan sonra dağılıma göre yeniden ayarlanacaktır (quantile-based binning).

---

## 2. Vize Kapsamı

Vize döneminde teslim edilecek çıktılar:
- [ ] Web scraping kodu (Python)
- [ ] Ham veri (raw_data.csv)
- [ ] Temizlenmiş veri (clean_data.csv)
- [ ] Veri keşif analizi (EDA notebook)
- [ ] Sınıf dağılımı görselleştirmeleri

> Model eğitimi final dönemine bırakılacaktır.

---

## 3. Veri Kaynakları

| Kaynak | Tür | Çekilecek Alanlar | Ban Riski |
|--------|-----|-------------------|-----------|
| **kitapyurdu.com** | Birincil | Başlık, yazar, fiyat, sayfa, yayınevi, kategori, puan, yorum sayısı | Düşük |
| **idefix.com** | İkincil | Başlık, yazar, fiyat, açıklama, kategori, puan | Düşük |
| **Goodreads (liste sayfaları)** | Zenginleştirme | Rating, oy sayısı, açıklama (İngilizce kitaplar için) | Orta |

**Hedef veri sayısı:** En az **2000 kitap** (sınıf başına ~400)

---

## 4. Klasör Yapısı

```
makine öğrenmesi/
├── PROJE_PLANI.md
├── requirements.txt
├── data/
│   ├── raw/
│   │   └── kitapyurdu_raw.csv
│   └── clean/
│       └── kitaplar_clean.csv
├── scraper/
│   ├── kitapyurdu_scraper.py
│   ├── idefix_scraper.py
│   └── utils.py
├── notebooks/
│   ├── 01_eda.ipynb
│   └── 02_temizleme.ipynb
└── reports/
    └── veri_raporu.md
```

---

## 5. Teknik Yığın

```
Python 3.10+
requests          # HTTP istekleri
beautifulsoup4    # HTML parse
selenium          # JS-render gerekirse
pandas            # Veri işleme
numpy             # Sayısal işlemler
matplotlib        # Görselleştirme
seaborn           # İstatistiksel grafik
tqdm              # İlerleme çubuğu
fake-useragent    # User-agent rotasyonu
```

---

## 6. Adım Adım Plan

### Aşama 1 — Hazırlık (1 gün)
- [ ] Sanal ortam kur (`venv` / `conda`)
- [ ] `requirements.txt` oluştur
- [ ] Klasör yapısını oluştur
- [ ] Kitapyurdu kategori URL'lerini listele

### Aşama 2 — Web Scraping (3-4 gün)
- [ ] **kitapyurdu_scraper.py** yaz:
  - Kategori listeleme sayfasından kitap linklerini topla
  - Her kitap detay sayfasından alanları çek
  - **Ban riskini düşürmek için:**
    - `time.sleep(2-5)` random bekleme
    - User-Agent rotasyonu
    - Her 50 istekte 30 sn mola
    - `requests.Session()` kullan
- [ ] Veriyi CSV'ye yaz (incremental — kaza halinde kayıp olmasın)
- [ ] **idefix_scraper.py** ile aynı kitapları zenginleştir
- [ ] Toplam 2000+ kitap topla

### Aşama 3 — Veri Temizleme (2 gün)
- [ ] **Eksik değer analizi** → `df.isnull().sum()`
- [ ] **Duplike kayıt** → ISBN/başlık+yazar bazlı
- [ ] **Aykırı değer** → fiyat, sayfa sayısı için IQR
- [ ] **Metin temizleme** (açıklama, başlık):
  - Lowercase
  - Noktalama, özel karakter temizle
  - Türkçe stopword listesi
  - Lemmatization (Zeyrek / TurkishStemmer)
- [ ] **Tür normalizasyonu** → Çok dağınık kategorileri 5-10 ana kategoriye indir
- [ ] **Hedef değişken oluşturma** → puan → 5 sınıf (qcut)
- [ ] Temiz veriyi `data/clean/kitaplar_clean.csv` olarak kaydet

### Aşama 4 — Veri Keşif Analizi / EDA (1 gün)
- [ ] Sınıf dağılımı bar chart
- [ ] Sayısal özelliklerin histogramları
- [ ] Korelasyon ısı haritası
- [ ] Tür × Puan dağılımı (boxplot)
- [ ] Yayınevi başına ortalama puan (top 20)
- [ ] **Dengesiz sınıf var mı?** → not düş

### Aşama 5 — Rapor (1 gün)
- [ ] Veri toplama metodolojisi
- [ ] Toplanan kayıt sayısı, sınıf dağılımı
- [ ] Karşılaşılan zorluklar (rate limit, eksik veri, vs.)
- [ ] EDA grafikleri
- [ ] Sonraki adımlar (final dönemi modelleme planı)

---

## 7. Ban Riskini Düşürme Stratejisi

| Risk | Önlem |
|------|-------|
| Hızlı istek atma | `time.sleep(random.uniform(2, 5))` |
| Aynı User-Agent | `fake-useragent` ile rotasyon |
| Aynı IP'den çok istek | Günde max 3000 istek, geceleri çek |
| robots.txt ihlali | Her sitenin `/robots.txt` dosyasını oku |
| Bot tespiti | `Accept-Language`, `Referer` header ekle |
| Hata loglarını görmemek | Her istekte status kodu logla |

---

## 8. Veri Şeması (Toplanacak Alanlar)

| Alan | Tip | Açıklama |
|------|-----|----------|
| `kitap_id` | int | Auto-increment |
| `baslik` | str | Kitap adı |
| `yazar` | str | Yazar adı |
| `yayinevi` | str | Yayınevi |
| `sayfa_sayisi` | int | Sayfa sayısı |
| `fiyat` | float | TL cinsinden |
| `kategori` | str | Ana kategori |
| `alt_kategori` | str | Alt kategori |
| `aciklama` | str | Kitap açıklaması (NLP için) |
| `basim_yili` | int | Yıl |
| `dil` | str | Türkçe / İngilizce / vs. |
| `puan` | float | 1.0 – 5.0 arası (HEDEF) |
| `yorum_sayisi` | int | Toplam yorum |
| `populerlik_sinifi` | str | 5 sınıftan biri (TÜRETİLECEK HEDEF) |

---

## 9. Risk ve Önlemler

| Risk | Önlem |
|------|-------|
| Site yapısı değişirse | Scraper modüler yazılacak (her alan ayrı fonksiyon) |
| Sınıflar dengesiz olursa | qcut ile eşit dağılım, ya da SMOTE notu |
| Eksik veri çoksa | Önce alanı tamamen drop, sonra imputation |
| Yeterli kitap toplanamazsa | Goodreads + Wikipedia listeleri ile destekle |

---

## 10. Zaman Çizelgesi (Vize için)

| Gün | Aşama |
|-----|-------|
| 1 | Hazırlık + scraper iskeleti |
| 2-3 | kitapyurdu scraping |
| 4 | idefix scraping |
| 5-6 | Veri temizleme |
| 7 | EDA + görselleştirme |
| 8 | Rapor + teslim |

---

## 11. Teslim Çıktıları

1. `scraper/` klasörü — çalışan scraping kodu
2. `data/raw/kitapyurdu_raw.csv` — ham veri
3. `data/clean/kitaplar_clean.csv` — temiz veri (2000+ satır)
4. `notebooks/01_eda.ipynb` — keşif analizi
5. `notebooks/02_temizleme.ipynb` — temizleme adımları
6. `reports/veri_raporu.md` — yazılı rapor
7. `PROJE_PLANI.md` — bu dosya
