# Çok Kaynaklı Web Verileriyle Kitap Popülerlik Sınıflandırma Sistemi
## Vize Dönemi Raporu

**Öğrenci Adı:** [Ad Soyad]
**Öğrenci No:** [Numara]
**Ders:** Makine Öğrenmesi
**Dönem:** Vize
**Tarih:** [GG.AA.YYYY]

---

## İçindekiler

1. [Giriş](#1-giriş)
2. [Projenin Amacı ve Kapsamı](#2-projenin-amacı-ve-kapsamı)
3. [Problem Tanımı](#3-problem-tanımı)
4. [Veri Kaynakları](#4-veri-kaynakları)
5. [Web Scraping Metodolojisi](#5-web-scraping-metodolojisi)
6. [Toplanan Veri](#6-toplanan-veri)
7. [Veri Temizleme Süreci](#7-veri-temizleme-süreci)
8. [Hedef Değişken Seçimi: Metodoloji Bulgusu](#8-hedef-değişken-seçimi-metodoloji-bulgusu)
9. [Veri Keşif Analizi (EDA)](#9-veri-keşif-analizi-eda)
10. [Karşılaşılan Zorluklar](#10-karşılaşılan-zorluklar)
11. [Sonuç ve Sonraki Adımlar](#11-sonuç-ve-sonraki-adımlar)
12. [Kaynakça](#12-kaynakça)

---

## 1. Giriş

Günümüzde okuyucular kitap seçimi yaparken büyük ölçüde online platformlardaki değerlendirmelere ve okuyucu yorumlarına güvenmektedir. Bir kitabın popülerlik seviyesini, yayınlandığı andan itibaren sahip olduğu özelliklere (yazar, yayınevi, sayfa sayısı, fiyat, kategori, açıklama içeriği vb.) bakarak önceden tahmin etmek; hem okuyucular için keşif aracı, hem de yayınevleri için pazarlama stratejisi açısından değerli bir problemdir.

Bu projede, çok sınıflı bir sınıflandırma problemi olarak ele alınan **kitap popülerlik tahmini** için web scraping yöntemiyle Türkiye'nin önde gelen kitap satış platformundan veri toplanmış, temizlenmiş ve keşif analizine tabi tutulmuştur. Vize dönemi kapsamında model eğitimi yapılmamış; **veri toplama, temizleme ve keşif analizi** aşamaları raporlanmıştır.

---

## 2. Projenin Amacı ve Kapsamı

### 2.1 Amaç
Web ortamındaki kitap satış platformlarından elde edilen veriler kullanılarak, bir kitabın okuyucu nezdindeki **popülerlik seviyesini 5 sınıfa** ayıran bir makine öğrenmesi modeli geliştirilebilmesi için gerekli veri altyapısını oluşturmak.

### 2.2 Vize Kapsamı
- Web scraping yöntemiyle veri toplama
- Ham verinin yapısal hale getirilmesi
- Eksik, tekrarlı ve hatalı verilerin temizlenmesi
- Hedef değişkenin (popülerlik sınıfı) oluşturulması
- Veri keşif analizi ve görselleştirme

### 2.3 Kapsam Dışı (Final Dönemi)
- Özellik mühendisliği (feature engineering)
- Model seçimi ve eğitimi
- Hiperparametre optimizasyonu
- Performans değerlendirmesi

---

## 3. Problem Tanımı

### 3.1 Problem Türü
Çok sınıflı sınıflandırma (Multi-class Classification)

### 3.2 Hedef Değişken: Popülerlik Sınıfı
Bir kitabın okuyucu yorum sayısı, **quantile-based binning** (`pandas.qcut`) yöntemiyle 5 dengeli sınıfa ayrılmıştır.

| Sınıf | Yorum Sayısı Aralığı | Açıklama |
|-------|---------------------|----------|
| 1 — Çok Düşük | 1 – 2 | Yeni / az okunmuş kitaplar |
| 2 — Düşük | 3 – 7 | Niş ilgi gören kitaplar |
| 3 — Orta | 8 – 22 | Vasat popülerlik |
| 4 — Yüksek | 23 – 67 | İyi tanınan kitaplar |
| 5 — Çok Yüksek | 68 – 5311 | Best-seller / kült kitaplar |

> Aralıklar veri toplandıktan sonra `pandas.qcut` ile dağılıma göre belirlenmiştir.

---

## 4. Veri Kaynakları

API kullanım kısıtlaması nedeniyle veriler yalnızca HTML scraping yöntemiyle elde edilmiştir.

| Kaynak | URL | Rol |
|--------|-----|-----|
| **kitapyurdu.com** | https://www.kitapyurdu.com | Birincil veri kaynağı |

### 4.1 Kaynak Seçim Gerekçesi
- **kitapyurdu.com:** Geniş kategori yapısı, statik HTML, **Schema.org microdata** desteği (yapısal veri) ile alanların tutarlı çekilmesini sağlıyor. Ban riski oluşturan agresif bot tespit sistemleri bulunmamaktadır.
- **Sahibinden, Hepsiburada, Trendyol gibi siteler tercih edilmemiştir** çünkü bot tespit sistemleri agresiftir ve ban riski yüksektir.

### 4.2 robots.txt Kontrolü
Sitenin `/robots.txt` dosyası incelenmiş, kullanılan kategori ve ürün dizinlerinin scraping'e kapalı olmadığı doğrulanmıştır.

### 4.3 Çekilen Kategoriler
Kitap sınıflandırmasında çeşitlilik sağlamak için 6 farklı ana kategori seçilmiştir:

| Kategori | Çekilen Sayı |
|----------|--------------|
| Roman / Edebiyat | 473 |
| Tarih | 468 |
| Felsefe-Düşünce | 458 |
| Çocuk Kitapları | 446 |
| Psikoloji | 417 |
| Kişisel Gelişim | 376 |

---

## 5. Web Scraping Metodolojisi

### 5.1 Kullanılan Kütüphaneler
```
requests          # HTTP istekleri
beautifulsoup4    # HTML parse işlemleri
lxml              # Hızlı HTML parser
pandas            # Veriyi tabular yapıya dönüştürme
fake-useragent    # User-Agent rotasyonu
tqdm              # İlerleme takibi
```

### 5.2 Scraping Akışı
1. **Kategori sayfalarının taranması:** Her kategorinin sayfa numaraları sırayla gezildi.
2. **Kitap linklerinin toplanması:** Liste sayfalarından `/kitap/{slug}/{id}.html` desenli ürün URL'leri toplandı.
3. **Detay sayfası parse:** Her detay sayfasından hedef alanlar **Schema.org `itemprop` microdata** üzerinden çekildi (bu yöntem CSS class değişikliklerine karşı dayanıklıdır).
4. **CSV'ye yazma:** Her kitap çekildiğinde anlık olarak CSV'ye yazıldı (incremental writing — kaza halinde veri kaybını önler).

### 5.3 Ban Riskini Azaltma Önlemleri

| Önlem | Uygulama |
|-------|----------|
| İstekler arası bekleme | `time.sleep(random.uniform(2, 5))` |
| User-Agent rotasyonu | `fake-useragent` kütüphanesi ile her istekte yeni UA |
| Header zenginleştirme | `Accept-Language: tr-TR`, `Referer` eklendi |
| Oturum yönetimi | `requests.Session()` ile cookie yönetimi |
| Toplu mola | Her 50 istekte 30 saniyelik mola |
| Hata yönetimi | `try/except` + 3 kez retry, exponential backoff |
| Çekim zamanı | Site trafiğinin az olduğu saatler tercih edildi |

Bu önlemler sayesinde tüm scraping süresince **hiçbir IP banı veya 429 (Too Many Requests) hatası** alınmamıştır.

### 5.4 Çekilen Alanlar (Veri Şeması)

| Alan | Tip | Açıklama | Kaynak |
|------|-----|----------|--------|
| `kitap_id` | int | Otomatik artan kimlik | Türetildi |
| `baslik` | str | Kitap adı | `<h1>` |
| `yazar` | str | Yazar adı | `a[href*='/yazar/']` |
| `yayinevi` | str | Yayınevi | `[itemprop='brand'] [itemprop='name']` |
| `sayfa_sayisi` | int | Sayfa sayısı | Detay tablosu |
| `fiyat` | float | TL cinsinden satış fiyatı | `[itemprop='price']` |
| `kategori` | str | Ana kategori | URL'den |
| `aciklama` | str | Kitap açıklama metni | `[itemprop='description']` |
| `basim_yili` | int | Yayın yılı | Detay tablosu |
| `dil` | str | Kitabın dili | Detay tablosu |
| `puan` | float | 1.0 – 5.0 arası okuyucu puanı | `[itemprop='ratingValue']` |
| `yorum_sayisi` | int | Toplam yorum sayısı | `[itemprop='reviewCount']` |
| `populerlik_sinifi` | str | Türetilen 5 sınıftan biri (HEDEF) | qcut(yorum_sayisi) |

---

## 6. Toplanan Veri

### 6.1 Sayısal Özet

| Metrik | Değer |
|--------|-------|
| Toplam çekilen kitap sayısı | **2.954** |
| Aktif çekim süresi | ~3.5 saat |
| Ortalama çekim hızı | ~4 saniye / kitap |
| Başarısız istek oranı | < %1 |
| Ham veri dosya boyutu | ~3.2 MB |

### 6.2 Kategori Dağılımı (Ham Veri)

| Kategori | Kayıt Sayısı | Oran |
|----------|--------------|------|
| Roman | 473 | %16.0 |
| Tarih | 468 | %15.8 |
| Felsefe | 458 | %15.5 |
| Çocuk | 446 | %15.1 |
| Psikoloji | 417 | %14.1 |
| Kişisel Gelişim | 376 | %12.7 |
| Diğer (kaynak) | 316 | %10.7 |

---

## 7. Veri Temizleme Süreci

### 7.1 Eksik Değer Yönetimi

| Alan | İşlem |
|------|-------|
| `puan` veya `yorum_sayisi` eksik | **Kayıt silindi** (hedef için kritik) |
| `sayfa_sayisi` eksik | Medyan ile dolduruldu |
| `basim_yili` eksik | Mod ile dolduruldu |
| `fiyat` eksik | Medyan ile dolduruldu |
| `aciklama` eksik | Boş string ile dolduruldu |

**Toplam silinen eksik kayıt:** 284 (puan/yorum eksik)

### 7.2 Tekrarlı Kayıt Temizleme
Başlık + yazar bazlı duplike kontrolüyle **32 tekrarlı kayıt** silindi.

### 7.3 Aykırı Değer Analizi
Sayısal alanlar için **persantil bazlı kırpma (1-99 quantile clipping)** uygulandı:
- `fiyat`: aşırı pahalı/ucuz uçlar kırpıldı
- `sayfa_sayisi`: aşırı kalın/ince uçlar kırpıldı

### 7.4 Metin Temizleme (Açıklama ve Başlık)
1. **Lowercase** dönüşümü
2. **HTML etiketlerinin** temizlenmesi
3. **Noktalama ve özel karakterlerin** kaldırılması (Türkçe karakterler korundu)
4. **Türkçe stopword listesi** ile durak kelimelerin çıkarılması (ve, ile, bu, için, vb. ~35 kelime)
5. **Boşluk normalizasyonu** (birden fazla boşluk → tek boşluk)
6. **Kısa token filtreleme** (uzunluk ≤ 1 olan tokenler atıldı)

### 7.5 Kategori Normalizasyonu
"Edebiyat" kategorisi "Roman" altına birleştirildi (içerik benzerliği nedeniyle).

### 7.6 Hedef Değişkenin Oluşturulması
```python
df['populerlik_sinifi'] = pd.qcut(
    df['yorum_sayisi'],
    q=5,
    labels=['Çok Düşük', 'Düşük', 'Orta', 'Yüksek', 'Çok Yüksek']
)
```

### 7.7 Temizleme Sonrası Özet

| Metrik | Değer |
|--------|-------|
| Temizleme öncesi kayıt | 2.954 |
| Temizleme sonrası kayıt | **2.638** |
| Kayıp oranı | %10.7 |
| Eşsiz yazar sayısı | 1.640 |
| Eşsiz yayınevi sayısı | 296 |
| Ortalama fiyat | 208,16 TL |
| Ortalama sayfa sayısı | 243 |
| Ortalama yorum sayısı | 79 |

---

## 8. Hedef Değişken Seçimi: Metodoloji Bulgusu

Veri toplama tamamlandıktan sonra **kritik bir metodolojik bulgu** ortaya çıkmıştır:

### 8.1 Sorun: `puan` Değişkeninin Düşük Varyansı
Toplanan 2.670 geçerli kayıttan **%84'ü tam 5,0 puana** sahipken, geri kalanı yalnızca 4 farklı değer (1.0, 2.0, 3.0, 4.0) almaktadır.

| Puan | Kayıt Sayısı | Oran |
|------|--------------|------|
| 5.0 | 2.253 | %84 |
| 4.0 | 409 | %15 |
| 3.0 | 5 | %0.2 |
| 2.0 | 1 | < %0.1 |
| 1.0 | 2 | < %0.1 |

Bu dağılım nedeniyle puan üzerinden 5 dengeli sınıf oluşturulması **`pandas.qcut`** ile teknik olarak başarısız olmuş (bin sınırları çakıştığı için), oluşturulsa bile öğrenilebilir bir sınyal vermeyecektir.

### 8.2 Çözüm: `yorum_sayisi` Değişkenine Geçiş
Hedef değişken **okuyucu yorum sayısı** üzerinden yeniden tanımlandı. Bu seçim hem teknik hem akademik açıdan daha sağlam bir popülerlik göstergesidir:

- **Sürekli ve geniş dağılım:** 1 – 5311 aralığında, 5 farklı quantile dilimine bölünebilir.
- **Akademik yorumu daha güçlü:** Popülerlik = okuyucu kitlesinin büyüklüğü (`reach`), sadece beğeni puanı değil.
- **Sınıf dengesi:** 5 sınıf da 476-623 arasında oldukça dengeli dağılır.

### 8.3 Yeni Sınıf Dağılımı

| Sınıf | Kayıt | Yorum Sayısı Aralığı |
|-------|-------|----------------------|
| Çok Düşük | 623 | 1 – 2 |
| Düşük | 476 | 3 – 7 |
| Orta | 493 | 8 – 22 |
| Yüksek | 522 | 23 – 67 |
| Çok Yüksek | 524 | 68 – 5.311 |

> Bu bulgu, gerçek dünya verisiyle çalışmanın doğal bir parçasıdır ve raporlanması projenin akademik şeffaflığını artırır.

---

## 9. Veri Keşif Analizi (EDA)

> Tüm grafikler [`notebooks/01_eda.ipynb`](notebooks/01_eda.ipynb) dosyasında üretilmiştir ve [`reports/figures/`](reports/figures/) klasörü altında PNG formatında saklanmaktadır.

### 9.1 Sınıf Dağılımı

![Sınıf Dağılımı](reports/figures/01_sinif_dagilimi.png)

**Yorum:** 5 sınıf 476-623 arasında dengeli bir dağılım göstermektedir. "Çok Düşük" sınıfı (623) hafif baskındır, ancak SMOTE veya class-weight gerektirmeyecek seviyededir.

### 9.2 Sayısal Özelliklerin Dağılımı

![Sayısal Dağılımlar](reports/figures/02_sayisal_dagilim.png)

**Yorum:**
- `fiyat`: Sağa çarpık, çoğu kitap 100-300 TL aralığında.
- `sayfa_sayisi`: Yaklaşık normal dağılım, mod ~200 sayfa.
- `yorum_sayisi`: Aşırı sağa çarpık (long-tail), log dönüşümü gerekebilir.
- `puan`: 5'te yığılmış (Bölüm 8'de tartışıldı).

### 9.3 Korelasyon Analizi

![Korelasyon](reports/figures/03_korelasyon.png)

**Yorum:** Sayısal özellikler arası korelasyonlar genelde düşük; bu durum çoklu doğrusal bağıntı (multicollinearity) riskini azaltır ve model için olumludur.

### 9.4 Kategori × Puan İlişkisi

![Kategori-Puan Boxplot](reports/figures/04_kategori_puan.png)

**Yorum:** Tüm kategorilerde medyan puan 5.0 civarındadır — bu da puan değişkeninin neden hedef olarak kullanılamadığını görsel olarak doğrular.

### 9.5 Kategori × Popülerlik Sınıfı Çapraz Tablo

![Kategori-Sınıf Heatmap](reports/figures/05_kategori_sinif.png)

**Yorum:** Bazı kategoriler (örn. Roman, Psikoloji) "Çok Yüksek" sınıfında daha yoğunken, Tarih ve Felsefe gibi niş kategoriler "Düşük/Orta" sınıflarda yığılma göstermektedir. Bu, kategorinin önemli bir özellik olacağına işaret eder.

### 9.6 En Popüler 10 Yayınevi

![Top Yayınevi](reports/figures/06_top_yayinevi.png)

**Yorum:** Özellikle klasik edebiyat yayınevleri (en az 5 kitaplı) yüksek ortalama puana sahiptir.

### 9.7 Açıklamada En Sık Geçen Kelimeler

![Top Kelimeler](reports/figures/07_top_kelimeler.png)

**Yorum:** NLP modellerinde TF-IDF için temel hazırlık. Türkçe stopword'ler temizlendiği için anlamlı kelimeler öne çıkmıştır.

---

## 10. Karşılaşılan Zorluklar

| Zorluk | Çözüm |
|--------|-------|
| **Site CSS class'ları değişken** | Schema.org `itemprop` microdata'sı kullanılarak HTML değişikliklerine dayanıklı parser yazıldı |
| **Tarih formatı (DD.MM.YYYY)** | Regex (`(19\|20)\d{2}`) ile sadece yıl çıkarıldı |
| **Türkçe ondalık ayraç (virgül)** | Sayı dönüştürmede virgül/nokta için koşullu mantık eklendi |
| **Puan değişkeninin %84 oranında 5.0 olması** | Hedef değişken `yorum_sayisi`'na geçirildi (Bölüm 8) |
| **Kategori sayfaları link listesinde karışıyor** | Regex ile sıkı URL filtresi (`/kitap/{slug}/{id}.html`) eklendi |
| **Yavaş çekim hızı (ban riskini azaltmak için)** | Multi-thread tercih edilmedi; saatlerce arka planda incremental çalıştırıldı |
| **İlk denemede yetersiz veri (942 kitap)** | Sayfa limiti 8 → 25 çıkarılıp incremental yeniden çalıştırıldı, hedef aşıldı |

---

## 11. Sonuç ve Sonraki Adımlar

### 11.1 Vize Döneminde Tamamlananlar
- [x] **2.638 kitap** içeren temizlenmiş veri seti oluşturuldu.
- [x] Veri 13 anlamlı özellik ve **5 dengeli sınıflı** bir hedef değişkenle yapılandırıldı.
- [x] Eksik, tekrarlı ve aykırı değer temizlemeleri uygulandı.
- [x] Hedef değişken seçimi metodolojik olarak değerlendirilip `puan` yerine `yorum_sayisi` üzerinden tanımlandı.
- [x] 7 farklı görselleştirme ile keşif analizi raporlandı.
- [x] Schema.org microdata ile dayanıklı bir scraping mimarisi kuruldu.

### 11.2 Final Dönemi İçin Planlananlar
1. **Özellik Mühendisliği:** TF-IDF (açıklama metni), kategorik encoding (One-Hot / Target), ölçekleme (StandardScaler).
2. **Log dönüşümü:** Sağa çarpık `yorum_sayisi` ve `fiyat` için log1p uygulanması.
3. **Model Karşılaştırması:** Logistic Regression, Random Forest, XGBoost, SVM.
4. **Hiperparametre Optimizasyonu:** GridSearchCV / Optuna ile en iyi modelin bulunması.
5. **Performans Metrikleri:** Accuracy, F1-Macro, Confusion Matrix, ROC-AUC (One-vs-Rest).
6. **Dengesizlik Yönetimi:** Hafif dengesizlik için `class_weight='balanced'` denemesi.
7. **Cross-validation:** Stratified K-Fold (k=5).

---

## 12. Kaynakça

- kitapyurdu.com (Erişim tarihi: 2026-04-27)
- Mitchell, R. (2018). *Web Scraping with Python*. O'Reilly Media.
- Pandas Documentation — https://pandas.pydata.org/docs/
- Beautiful Soup Documentation — https://www.crummy.com/software/BeautifulSoup/bs4/doc/
- Schema.org — https://schema.org/Book
- Scikit-learn Documentation — https://scikit-learn.org/

---

## EK: Proje Dosya Yapısı

```
makine öğrenmesi/
├── PROJE_PLANI.md
├── VIZE_RAPORU.md
├── requirements.txt
├── data/
│   ├── raw/
│   │   └── kitapyurdu_raw.csv      (2.954 satır)
│   └── clean/
│       └── kitaplar_clean.csv      (2.638 satır)
├── scraper/
│   ├── utils.py
│   ├── kitapyurdu_scraper.py
│   ├── idefix_scraper.py
│   └── clean_data.py
├── notebooks/
│   └── 01_eda.ipynb
└── reports/
    └── figures/
        ├── 01_sinif_dagilimi.png
        ├── 02_sayisal_dagilim.png
        ├── 03_korelasyon.png
        ├── 04_kategori_puan.png
        ├── 05_kategori_sinif.png
        ├── 06_top_yayinevi.png
        └── 07_top_kelimeler.png
```
