"""Скачивает фото постов из открытого Telegram-канала по тегам магазинов."""
import html, os, pathlib, re, sys, urllib.request

CHANNEL = "skidki_ge"
TAGS = [t.strip().lower() for t in os.environ.get("TAGS", "libre_ge").split(",") if t.strip()]
MAX_IMAGES = int(os.environ.get("MAX_IMAGES", "8"))
PAGES = 4
OUT = pathlib.Path(os.environ.get("OUT", "work"))


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def parse(page):
    parts = re.split(rf'data-post="{CHANNEL}/(\d+)"', page)
    for pid, body in zip(parts[1::2], parts[2::2]):
        photos = re.findall(
            r"tgme_widget_message_photo_wrap[^>]*background-image:url\('([^']+)'\)", body)
        m = re.search(r'tgme_widget_message_text[^>]*>(.*?)</div>', body, re.S)
        text = html.unescape(re.sub(r"<[^>]+>", " ", m.group(1))) if m else ""
        yield int(pid), " ".join(text.split()), photos


def main():
    OUT.mkdir(exist_ok=True)
    posts, before = {}, None
    for _ in range(PAGES):
        url = f"https://t.me/s/{CHANNEL}" + (f"?before={before}" if before else "")
        found = list(parse(get(url).decode("utf-8", "replace")))
        if not found:
            break
        for pid, text, photos in found:
            posts[pid] = (text, photos)
        before = min(p[0] for p in found)
    lines, n = [], 0
    for pid in sorted(posts, reverse=True):
        text, photos = posts[pid]
        if not photos or "#" not in text:
            continue
        if "*" not in TAGS and not any(f"#{t}" in text.lower().replace("# ", "#") for t in TAGS):
            continue
        for src in photos[:4]:  # не больше 4 фото с поста, чтобы влезло больше магазинов
            if n >= MAX_IMAGES:
                break
            if src.startswith("//"):
                src = "https:" + src
            if not src.startswith("https://"):
                continue
            n += 1
            name = f"img{n:02}.jpg"
            (OUT / name).write_bytes(get(src))
            lines.append(f"{name} | https://t.me/{CHANNEL}/{pid} | {text[:200]}")
    (OUT / "index.txt").write_text("\n".join(["Сегодня: " + __import__("datetime").date.today().isoformat()] + lines), encoding="utf-8")
    print(f"posts seen: {len(posts)}, images saved: {n}")
    if not n:
        sys.exit("Не нашёл ни одной картинки по тегам: " + ", ".join(TAGS))


if __name__ == "__main__":
    main()
