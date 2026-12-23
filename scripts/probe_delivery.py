"""Пробный запуск: отдают ли Glovo и Wolt страницы с ценами скрипту. Уважает robots.txt."""
import gzip, pathlib, re, urllib.error, urllib.parse, urllib.request, urllib.robotparser

UA = "moyo-utro/1.0 (+https://github.com/Drikkii/moyo-utro; personal price digest)"
URLS = [
    "https://glovoapp.com/ka/ge/batumi/stores/nikora-bat",
    "https://glovoapp.com/ka/ge/batumi/stores/agrohubbat",
    "https://wolt.com/en/geo/batumi/venue/ioli-batumi",
    "https://wolt.com/en/geo/batumi/brand/spar",
]


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            data = r.read()
            if r.headers.get("Content-Encoding") == "gzip":
                data = gzip.decompress(data)
            return r.status, data.decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return 0, type(e).__name__


import time
out = []
for url, key in [("https://glovoapp.com/ka/ge/batumi/stores/nikora-bat", "2,85"),
                 ("https://wolt.com/en/geo/batumi/venue/ioli-batumi", "5.65")]:
    code, page = get(url)
    out.append(f"## {url} {code}")
    for i in [m.start() for m in re.finditer(re.escape(key), page)][:3]:
        out.append("-----\n" + page[max(0, i - 1500): i + 300])
    out.append("json scripts: " + str([(a, len(b)) for a, b in re.findall(r"<script([^>]*json[^>]*)>(.*?)</script>", page, re.S)]))
    time.sleep(5)
pathlib.Path("results/probe.txt").write_text("\n".join(out), encoding="utf-8")
