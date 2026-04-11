"""Загрузка портретов с randomuser.me (фото реальных людей для демо/макетов).

Условия использования изображений: https://randomuser.me/copyright
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO

from PIL import Image

USER_AGENT = 'Mozilla/5.0 (compatible; DentalClinicDemo/1.0; +https://randomuser.me/)'

# Как на карточках врача в шаблоне
TARGET_SIZE = (400, 500)


def _cover_crop(im: Image.Image, width: int, height: int) -> Image.Image:
    im = im.convert('RGB')
    sw, sh = im.size
    scale = max(width / sw, height / sh)
    nw, nh = int(sw * scale), int(sh * scale)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - width) // 2
    top = (nh - height) // 2
    return im.crop((left, top, left + width, top + height))


def portrait_jpeg_from_url(url: str, *, quality: int = 88) -> bytes:
    req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read()
    im = Image.open(BytesIO(raw))
    im = _cover_crop(im, TARGET_SIZE[0], TARGET_SIZE[1])
    buf = BytesIO()
    im.save(buf, format='JPEG', quality=quality, optimize=True)
    return buf.getvalue()


def fetch_randomuser_portrait_jpegs(count: int, *, max_workers: int = 8) -> list[bytes]:
    """Один запрос к API, затем параллельная загрузка крупных фото."""
    n = min(max(count, 1), 5000)
    api_url = f'https://randomuser.me/api/?results={n}&noinfo'
    req = urllib.request.Request(api_url, headers={'User-Agent': USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        payload = json.loads(resp.read().decode('utf-8'))
    urls = [row['picture']['large'] for row in payload['results']]
    if len(urls) != n:
        raise ValueError('randomuser.me: неожиданное число результатов')

    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        return list(pool.map(portrait_jpeg_from_url, urls))


def fetch_portraits_or_raise(count: int) -> list[bytes]:
    try:
        return fetch_randomuser_portrait_jpegs(count)
    except (urllib.error.URLError, urllib.error.HTTPError, OSError, ValueError, KeyError) as e:
        raise RuntimeError(str(e)) from e
