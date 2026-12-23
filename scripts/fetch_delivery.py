"""Скидки из доставок (Glovo, Wolt) в work/delivery.txt. Уважает robots.txt, ошибки не роняют сбор."""
import gzip, html, json, os, pathlib, re, time, urllib.parse, urllib.request, urllib.robotparser

UA = "moyo-utro/1.0 (+https://github.com/Drikkii/moyo-utro; personal price digest)"
SOURCES = [  # (магазин, адрес)
    ("Nikora (Glovo)", "https://glovoapp.com/ka/ge/batumi/stores/nikora-bat"),
    ("Agrohub (Glovo)", "https://glovoapp.com/ka/ge/batumi/stores/agrohubbat"),
    ("IOLI (Wolt)", "https://wolt.com/en/geo/batumi/venue/ioli-batumi"),
    ("Spar (Wolt)", "https://wolt.com/en/geo/batumi/venue/spar-gorgiladze"),
    ("Carrefour (Wolt)", "https://wolt.com/en/geo/batumi/venue/carrefour-batumi"),
    ("Daily (Wolt)", "https://wolt.com/en/geo/batumi/venue/daily-batumi"),
    ("Libre (Wolt)", "https://wolt.com/en/geo/batumi/venue/libre-batumi-gorgasali-622"),
    ("Magniti (Wolt)", "https://wolt.com/en/geo/batumi/venue/magniti-pushkini"),
    ("Goodwill (Wolt)", "https://wolt.com/en/geo/batumi/venue/goodwill-batumi"),
    ("Europroduct (Wolt)", "https://wolt.com/en/geo/batumi/venue/europroduct-batumi"),
    ("Wolt Market (Wolt)", "https://wolt.com/en/geo/batumi/venue/wolt-market-batumi"),
]
PER_STORE = 15
OUT = pathlib.Path(os.environ.get("OUT", "work"))


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            data = gzip.decompress(data)
    return data.decode("utf-8", "replace")


def allowed(url):
    parts = urllib.parse.urlparse(url)
    rp = urllib.robotparser.RobotFileParser()
    rp.parse(get(f"{parts.scheme}://{parts.netloc}/robots.txt").splitlines())
    return rp.can_fetch(UA, url)


def glovo(page):
    """Плитки товаров: название, новая цена, старая цена."""
    pattern = (r'ItemTile_title[^>]*>([^<]+)</h3>.{0,300}?ItemTile_discountedPrice[^>]*>([^<]+)<'
               r'.{0,200}?ItemTile_originalPrice[^>]*>([^<]+)<')
    for name, new, old in re.findall(pattern, page, re.S):
        num = lambda s: float(re.sub(r"[^\d,.]", "", s).replace(",", "."))
        yield html.unescape(name).strip(), num(old), num(new)


def wolt(page):
    """Цены в тетри лежат в JSON query-state."""
    m = re.search(r'<script[^>]*class="query-state"[^>]*>(.*?)</script>', page, re.S)
    if not m:
        return
    raw = m.group(1).strip()
    stack = [json.loads(urllib.parse.unquote(raw) if raw.startswith("%") else raw)]
    while stack:
        x = stack.pop()
        if isinstance(x, list):
            stack.extend(x)
        elif isinstance(x, dict):
            stack.extend(x.values())
            name, price, old = x.get("name"), x.get("price"), x.get("original_price")
            if isinstance(name, str) and isinstance(price, int) and isinstance(old, int) and old > price > 0:
                yield name.strip(), old / 100, price / 100


def main():
    OUT.mkdir(exist_ok=True)
    lines = []
    for store, url in SOURCES:
        try:
            if not allowed(url):
                print(f"{store}: запрещено robots.txt")
                continue
            parse = glovo if "glovoapp.com" in url else wolt
            items = {(n, o, p) for n, o, p in parse(get(url)) if o > p}
            best = sorted(items, key=lambda i: (i[2] / i[1], i[0]))[:PER_STORE]
            print(f"{store}: скидок {len(items)}, взято {len(best)}")
            lines += [f"{n} | {store} | {o:.2f} | {p:.2f} | {url}" for n, o, p in best]
        except Exception as e:
            print(f"{store}: не получилось ({type(e).__name__}: {e})")
        time.sleep(20)
    (OUT / "delivery.txt").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
