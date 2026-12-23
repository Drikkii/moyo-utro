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


out, robots = [], {}
for url in URLS:
    host = "https://" + urllib.parse.urlparse(url).netloc
    if host not in robots:
        code, text = get(host + "/robots.txt")
        rp = urllib.robotparser.RobotFileParser()
        rp.parse(text.splitlines() if code == 200 else [])
        robots[host] = rp
        out.append(f"## robots {host}: {code}")
    if not robots[host].can_fetch(UA, url):
        out.append(f"## {url}\nrobots.txt запрещает, не открываю")
        continue
    code, page = get(url)
    plain = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", page, flags=re.S)
    plain = " ".join(re.sub(r"<[^>]+>", " ", plain).split())
    hits = [m.start() for m in re.finditer(r"₾|GEL", plain)]
    out.append(f"## {url}\nstatus {code}, bytes {len(page)}, price marks {len(hits)}")
    out += [plain[max(0, i - 80): i + 30] for i in hits[5:45:4]]
    out += sorted(set(re.findall(r"/venue/[a-z0-9-]+", page)))[:15]
pathlib.Path("results/probe.txt").write_text("\n".join(out), encoding="utf-8")
print("\n".join(out))
