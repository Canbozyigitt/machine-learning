"""
Kitapyurdu.com scraper.
Çıktı: data/raw/kitapyurdu_raw.csv
"""
import csv
import re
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

BASE = "https://www.kitapyurdu.com"

CATEGORY_URLS = {
    "Edebiyat":         "https://www.kitapyurdu.com/index.php?route=product/list&category_id=128",
    "Cocuk":            "https://www.kitapyurdu.com/index.php?route=product/list&category_id=2",
    "Tarih":            "https://www.kitapyurdu.com/index.php?route=product/list&category_id=41",
    "Felsefe":          "https://www.kitapyurdu.com/index.php?route=product/list&category_id=424",
    "Psikoloji":        "https://www.kitapyurdu.com/index.php?route=product/list&category_id=87",
    "KisiselGelisim":   "https://www.kitapyurdu.com/index.php?route=product/list&category_id=341",
}

OUT_FILE = DATA_RAW / "kitapyurdu_raw.csv"
FIELDNAMES = [
    "kategori", "url", "baslik", "yazar", "yayinevi", "sayfa_sayisi",
    "fiyat", "basim_yili", "dil", "puan", "yorum_sayisi", "aciklama",
]

MAX_PAGES_PER_CATEGORY = 25
TARGET_PER_CATEGORY = 500


def get_book_links(session, category_url: str, max_pages: int) -> list[str]:
    links = []
    seen = set()

    for page in range(1, max_pages + 1):
        url = f"{category_url}&page={page}"
        resp = polite_get(session, url, referer=BASE)
        if not resp:
            break

        soup = BeautifulSoup(resp.text, "lxml")
        anchors = soup.select("a[href*='/kitap/']")

        page_links = []
        for a in anchors:
            href = a.get("href", "")
            if "/kategori/" in href:
                continue
            if not re.match(r"^https?://[^/]+/kitap/[^/]+/\d+\.html", href):
                continue
            clean_url = href.split("?")[0]
            if clean_url in seen:
                continue
            seen.add(clean_url)
            page_links.append(clean_url)

        if not page_links:
            logger.info(f"  Sayfa {page}: link bulunamadı, kategori sonu.")
            break

        links.extend(page_links)
        logger.info(f"  Sayfa {page}: +{len(page_links)} link (toplam {len(links)})")
        sleep_polite()

    return links


def _itemprop(soup, name: str) -> str:
    el = soup.select_one(f"[itemprop='{name}']")
    if not el:
        return ""
    return el.get("content") or el.get_text(strip=True)


def parse_book_detail(session, url: str, kategori: str) -> dict | None:
    resp = polite_get(session, url, referer=BASE)
    if not resp:
        return None

    soup = BeautifulSoup(resp.text, "lxml")

    baslik = safe_text(soup.select_one("h1"))

    yazar = ""
    for a in soup.select("a[href*='/yazar/']"):
        href = a.get("href", "")
        if href.endswith(".html") or ".html?" in href:
            yazar = a.get_text(strip=True)
            break

    yayinevi = ""
    brand_node = soup.select_one("[itemprop='brand'] [itemprop='name']")
    if brand_node:
        yayinevi = brand_node.get("content") or brand_node.get_text(strip=True)

    fiyat = safe_float(_itemprop(soup, "price"))
    puan = safe_float(_itemprop(soup, "ratingValue"))
    rating_count = safe_int(_itemprop(soup, "ratingCount"))
    yorum_sayisi = safe_int(_itemprop(soup, "reviewCount")) or rating_count
    aciklama = _itemprop(soup, "description")

    sayfa_sayisi = None
    basim_yili = None
    dil = ""
    for row in soup.select("table.table tr, table.mb-0 tr"):
        cells = row.find_all(["td", "th"])
        if len(cells) < 2:
            continue
        label = cells[0].get_text(" ", strip=True).lower().rstrip(":")
        value = " ".join(c.get_text(" ", strip=True) for c in cells[1:])
        if "sayfa sayısı" in label or "sayfa sayisi" in label:
            sayfa_sayisi = safe_int(value)
        elif "yayın tarihi" in label or "basım yılı" in label or "basim yili" in label:
            year_match = re.search(r"(19|20)\d{2}", value)
            if year_match:
                basim_yili = int(year_match.group())
        elif label == "dil":
            dil = value.strip()

    return {
        "kategori": kategori,
        "url": url,
        "baslik": baslik,
        "yazar": yazar,
        "yayinevi": yayinevi,
        "sayfa_sayisi": sayfa_sayisi,
        "fiyat": fiyat,
        "basim_yili": basim_yili,
        "dil": dil,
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
        logger.info(f"Mevcut CSV: {len(seen_urls)} kayıt var, devam ediliyor.")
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
