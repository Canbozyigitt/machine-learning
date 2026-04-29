"""
Idefix.com scraper — kitap açıklamalarını zenginleştirme amaçlı.
Çıktı: data/raw/idefix_raw.csv
"""
import csv
import sys
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from tqdm import tqdm

sys.path.append(str(Path(__file__).resolve().parent.parent))
from scraper.utils import (
    DATA_RAW, build_session, polite_get, sleep_polite,
    batch_break, safe_text, safe_int, safe_float, logger,
)

BASE = "https://www.idefix.com"

CATEGORY_URLS = {
    "Edebiyat":  "https://www.idefix.com/edebiyat-c-3307772933",
    "Cocuk":     "https://www.idefix.com/cocuk-c-3307996396",
    "KurguDisi": "https://www.idefix.com/kurgu-disi-c-3307845571",
    "Egitim":    "https://www.idefix.com/egitim-basvuru-c-3307286423",
    "Din":       "https://www.idefix.com/din-c-3307806379",
}

OUT_FILE = DATA_RAW / "idefix_raw.csv"
FIELDNAMES = [
    "kategori", "url", "baslik", "yazar", "yayinevi",
    "fiyat", "puan", "yorum_sayisi", "aciklama",
]

MAX_PAGES_PER_CATEGORY = 6
TARGET_PER_CATEGORY = 300


def get_book_links(session, category_url: str, max_pages: int) -> list[str]:
    links = []
    seen = set()

    for page in range(1, max_pages + 1):
        url = f"{category_url}?Page={page}" if page > 1 else category_url
        resp = polite_get(session, url, referer=BASE)
        if not resp:
            break

        soup = BeautifulSoup(resp.text, "lxml")
        anchors = soup.select("a[href*='-p-']")

        page_links = []
        for a in anchors:
            href = a.get("href", "")
            if not href or "-p-" not in href:
                continue
            full_url = urljoin(BASE, href.split("?")[0])
            if full_url not in seen:
                seen.add(full_url)
                page_links.append(full_url)

        if not page_links:
            logger.info(f"  Sayfa {page}: link bulunamadı.")
            break

        links.extend(page_links)
        logger.info(f"  Sayfa {page}: +{len(page_links)} link (toplam {len(links)})")
        sleep_polite()

    return links


def parse_book_detail(session, url: str, kategori: str) -> dict | None:
    resp = polite_get(session, url, referer=BASE)
    if not resp:
        return None

    soup = BeautifulSoup(resp.text, "lxml")

    baslik = safe_text(soup.select_one("h1.product-title, h1"))

    yazar = ""
    yazar_node = soup.select_one("a.author-name, a[href*='/yazar/']")
    if yazar_node:
        yazar = safe_text(yazar_node)

    yayinevi = ""
    yayinevi_node = soup.select_one("a[href*='/yayinevi/'], div.publisher a")
    if yayinevi_node:
        yayinevi = safe_text(yayinevi_node)

    fiyat = None
    fiyat_node = soup.select_one("span.product-price, div.price-now")
    if fiyat_node:
        fiyat = safe_float(safe_text(fiyat_node))

    puan = None
    puan_node = soup.select_one("div.rating span.value, span.rating-value")
    if puan_node:
        puan = safe_float(safe_text(puan_node))

    yorum_sayisi = None
    yorum_node = soup.select_one("a.review-count, span.comment-count")
    if yorum_node:
        yorum_sayisi = safe_int(safe_text(yorum_node))

    aciklama = ""
    aciklama_node = soup.select_one("div.product-description, div#description, div.tab-content")
    if aciklama_node:
        aciklama = aciklama_node.get_text(" ", strip=True)

    return {
        "kategori": kategori,
        "url": url,
        "baslik": baslik,
        "yazar": yazar,
        "yayinevi": yayinevi,
        "fiyat": fiyat,
        "puan": puan,
        "yorum_sayisi": yorum_sayisi,
        "aciklama": aciklama,
    }


def init_csv() -> set[str]:
    DATA_RAW.mkdir(parents=True, exist_ok=True)
    seen_urls = set()

    if OUT_FILE.exists():
        with OUT_FILE.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                seen_urls.add(row["url"])
        logger.info(f"Mevcut CSV: {len(seen_urls)} kayıt var.")
    else:
        with OUT_FILE.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()

    return seen_urls


def append_row(row: dict) -> None:
    with OUT_FILE.open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writerow(row)


def main():
    seen_urls = init_csv()
    session = build_session()
    request_counter = 0

    for kategori, url in CATEGORY_URLS.items():
        logger.info(f"=== Kategori: {kategori} ===")
        links = get_book_links(session, url, MAX_PAGES_PER_CATEGORY)
        links = [l for l in links if l not in seen_urls][:TARGET_PER_CATEGORY]
        logger.info(f"İşlenecek kitap sayısı: {len(links)}")

        for link in tqdm(links, desc=kategori):
            try:
                row = parse_book_detail(session, link, kategori)
                if row and row["baslik"]:
                    append_row(row)
                    seen_urls.add(link)
            except Exception as e:
                logger.error(f"Hata: {link} -> {e}")

            request_counter += 1
            sleep_polite()
            batch_break(request_counter, every=50, seconds=30)

    logger.info(f"Tamamlandı. Toplam kayıt: {len(seen_urls)} -> {OUT_FILE}")


if __name__ == "__main__":
    main()
