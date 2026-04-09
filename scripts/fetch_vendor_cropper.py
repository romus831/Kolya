"""One-off: download Cropper.js into static/clinic/admin/. Run: python scripts/fetch_vendor_cropper.py"""
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "static" / "clinic" / "admin"
DEST.mkdir(parents=True, exist_ok=True)
BASE = "https://cdn.jsdelivr.net/npm/cropperjs@1.6.2/dist/"
for name in ("cropper.min.css", "cropper.min.js"):
    url = BASE + name
    out = DEST / name
    print("fetch", url)
    urllib.request.urlretrieve(url, out)
    print(" ->", out, out.stat().st_size, "bytes")
