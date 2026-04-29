import random
import time
import logging
from pathlib import Path

import requests
from fake_useragent import UserAgent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("scraper")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_RAW = PROJECT_ROOT / "data" / "raw"
DATA_CLEAN = PROJECT_ROOT / "data" / "clean"

_ua = UserAgent()


def build_session() -> requests.Session:
    session = requests.Session()
    session.headers.update({
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "tr-TR,tr;q=0.9,en;q=0.8",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    })
    return session


def polite_get(session: requests.Session, url: str, referer: str | None = None,
                timeout: int = 15, max_retries: int = 3) -> requests.Response | None:
    headers = {"User-Agent": _ua.random}
    if referer:
        headers["Referer"] = referer

    for attempt in range(1, max_retries + 1):
        try:
            resp = session.get(url, headers=headers, timeout=timeout)
            if resp.status_code == 200:
                return resp
            if resp.status_code in (429, 503):
                wait = 30 * attempt
                logger.warning(f"{resp.status_code} alındı, {wait}s bekleniyor: {url}")
                time.sleep(wait)
                continue
            logger.warning(f"HTTP {resp.status_code} -> {url}")
            return None
        except requests.RequestException as e:
            logger.warning(f"İstek hatası ({attempt}/{max_retries}): {e}")
            time.sleep(5 * attempt)
    return None


def sleep_polite(min_s: float = 2.0, max_s: float = 5.0) -> None:
    time.sleep(random.uniform(min_s, max_s))


def batch_break(counter: int, every: int = 50, seconds: int = 30) -> None:
    if counter > 0 and counter % every == 0:
        logger.info(f"{counter} istek tamamlandı, {seconds}s mola...")
        time.sleep(seconds)


def safe_text(node) -> str:
    if node is None:
        return ""
    return node.get_text(strip=True)


def safe_int(value: str) -> int | None:
    if not value:
        return None
    digits = "".join(ch for ch in value if ch.isdigit())
    return int(digits) if digits else None


def safe_float(value: str) -> float | None:
    if not value:
        return None
    cleaned = value.replace("TL", "").replace("₺", "").strip()
    if "," in cleaned:
        cleaned = cleaned.replace(".", "").replace(",", ".")
    try:
        return float(cleaned)
    except ValueError:
        return None

