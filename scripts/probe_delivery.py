import pathlib, re, sys, time
sys.path.insert(0, "scripts")
from fetch_delivery import get, allowed

out, found = [], set()
want = r"spar|carrefour|libre|daily|magniti|kalata|nabiji|goodwill|ioli|agrohub|nikora|europroduct|smart|tursa|wolt-market"
pages = ["https://glovoapp.com/ka/ge/batumi/", "https://glovoapp.com/ka/ge/batumi/categories/food_1",
         "https://glovoapp.com/ka/ge/batumi/stores/nikora-bat", "https://wolt.com/en/geo/batumi",
         "https://wolt.com/en/geo/batumi/brands"] + [
         f"https://wolt.com/en/geo/batumi/brand/{b}" for b in ("spar", "carrefour", "libre", "daily", "magniti", "2-nabiji")]
for url in pages:
    try:
        if not allowed(url):
            out.append(f"{url}: robots"); continue
        page = get(url)
        links = set(re.findall(r"/(?:ka|en)/ge/batumi/stores/[a-z0-9-]+|/(?:ka|en)/geo/batumi/venue/[a-z0-9-]+|/ka/ge/batumi/categories/[a-z0-9_-]+", page))
        hit = sorted(l for l in links if re.search(want + "|categories", l))
        found |= set(hit)
        out.append(f"{url}: ok, links {len(links)}")
    except Exception as e:
        out.append(f"{url}: {e}")
    time.sleep(20)
pathlib.Path("results/probe.txt").write_text("\n".join(out + sorted(found)), encoding="utf-8")
