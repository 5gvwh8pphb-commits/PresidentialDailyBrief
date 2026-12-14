"""Temporary: find out what Hanover / Michigan City's 403 is and what gets through."""
import urllib.request, ssl, re
URLS = ["https://www.hanover.k12.in.us/departments-home/administration",
        "https://www.educatemc.net/welcome-to-city/about-us/leadership"]
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
FULL = {"User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9", "Upgrade-Insecure-Requests": "1"}

def show(tag, code, headers, body):
    hs = {k.lower(): v for k, v in headers.items()}
    keep = {k: hs[k] for k in ("server", "cf-ray", "cf-mitigated", "x-cache", "via", "x-sucuri-id", "x-iinfo", "set-cookie") if k in hs}
    title = re.search(r"<title>(.*?)</title>", body or "", re.S | re.I)
    print(f"  {tag:22} {code}  {keep}  title={title.group(1).strip()[:80] if title else None!r}  len={len(body or '')}  admin={'superintendent' in (body or '').lower()}")

for url in URLS:
    print(url)
    for tag, h in (("urllib UA only", {"User-Agent": UA}), ("urllib full headers", FULL)):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
                show(tag, r.status, r.headers, r.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            show(tag, e.code, e.headers, e.read().decode("utf-8", "replace"))
        except Exception as e:
            print(f"  {tag:22} ERR {e}")
    try:
        from curl_cffi import requests as cr
        for imp in ("chrome", "safari"):
            r = cr.get(url, impersonate=imp, timeout=30)
            show(f"curl_cffi {imp}", r.status_code, r.headers, r.text)
    except Exception as e:
        print("  curl_cffi ERR", e)
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(user_agent=UA)
            resp = pg.goto(url, wait_until="networkidle", timeout=60000)
            pg.wait_for_timeout(5000)
            show("playwright chromium", resp.status if resp else None, resp.headers if resp else {}, pg.content())
            b.close()
    except Exception as e:
        print("  playwright ERR", str(e)[:200])
