"""Добавляет в таблицу скидок колонку «Стало, ₽» после «Стало, ₾»."""
import re
import sys

RATE = 34  # рублей за 1 лари
NUM = re.compile(r"\d+(?:[.,]\d+)?")


def rub(cell):
    m = NUM.search(cell)
    if not m:
        return "—"
    value = float(m.group().replace(",", ".")) * RATE
    return f"{int(value + 0.5)}{cell[m.end():]}"


def main(path):
    lines = open(path, encoding="utf-8").read().split("\n")
    col = None
    for i, line in enumerate(lines):
        if not line.startswith("|"):
            col = None
            continue
        cells = line.split("|")[1:-1]
        if col is None:
            names = [c.strip() for c in cells]
            if "Стало, ₾" not in names or "Стало, ₽" in names:
                continue
            col = names.index("Стало, ₾")
            cells.insert(col + 1, " Стало, ₽ ")
        elif set(line) <= set("|-: "):
            cells.insert(col + 1, "---")
        else:
            cells.insert(col + 1, f" {rub(cells[col].strip())} ")
        lines[i] = "|" + "|".join(cells) + "|"
    open(path, "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1])
