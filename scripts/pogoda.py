"""Почасовая погода в Батуми (запуск вечером = на завтра, утром = на сегодня) -> results/pogoda.md (Open-Meteo, без Claude)."""
import json, urllib.request, datetime
OFF = 24 if datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=4))).hour >= 12 else 0  # вечером берём завтра
DI = OFF // 24
URL = ("https://api.open-meteo.com/v1/forecast?latitude=41.6168&longitude=41.6367"
       "&hourly=temperature_2m,apparent_temperature,precipitation_probability,precipitation,weather_code,wind_speed_10m"
       "&daily=sunrise,sunset&timezone=Asia%2FTbilisi&forecast_days=2")
d = json.load(urllib.request.urlopen(URL, timeout=30))
h = d["hourly"]

def sky(c):
    for codes, label in [((0,), "☀️ ясно"), ((1,), "🌤 почти ясно"), ((2,), "⛅ переменно"), ((3,), "☁️ пасмурно"),
        ((45, 48), "🌫 туман"), ((51, 53, 55), "🌦 морось"), ((56, 57, 66, 67), "🧊 ледяной дождь"),
        ((61, 80), "🌧 небольшой дождь"), ((63, 81), "🌧 дождь"), ((65, 82), "🌧 ливень"),
        ((71, 73, 75, 77, 85, 86), "🌨 снег"), ((95, 96, 99), "⛈ гроза")]:
        if c in codes: return label
    return "—"

def t(x):
    if x is None: return "—"
    n = round(x); return f"+{n}°" if n > 0 else f"{n}°".replace("-", "−")

hours = range(7 + OFF, 24 + OFF)
temps = [h["temperature_2m"][i] for i in hours]
feels = [h["apparent_temperature"][i] for i in hours]
wet = [i for i in hours if (h["precipitation"][i] or 0) >= 0.2 or (h["precipitation_probability"][i] or 0) >= 50]
if not wet: rain = "Без дождя, зонт не нужен."
else:
    rain = f"Осадки возможны с {wet[0]-OFF:02}:00 до {min(wet[-1]-OFF+1, 24):02}:00, **зонт бери**."
day = d["daily"]["time"][DI]; y, m, dd = day.split("-")
out = [f"**От {t(min(temps))} до {t(max(temps))}, ощущается от {t(min(feels))} до {t(max(feels))}.** {rain}", "",
       f"🌅 Восход {d['daily']['sunrise'][DI][-5:]} · 🌇 Закат {d['daily']['sunset'][DI][-5:]} · прогноз на {dd}.{m}, время по Батуми · [Open-Meteo](https://open-meteo.com/)", "",
       "| Время | Погода | Темп. | Ощущается | Дождь | Ветер |", "|---|---|---|---|---|---|"]
for i in range(7 + OFF, 24 + OFF, 2):
    p = h["precipitation_probability"][i]; w = h["wind_speed_10m"][i]
    out.append(f"| {i-OFF:02}:00 | {sky(h['weather_code'][i])} | {t(h['temperature_2m'][i])} | {t(h['apparent_temperature'][i])} | {'—' if p is None else str(p)+'%'} | {round(w)} км/ч |")
open("results/pogoda.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
