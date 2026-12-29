#!/usr/bin/env python3

import json
import sys
from datetime import date
from urllib.error import URLError
from urllib.request import Request, urlopen


URL = (
    "https://api.open-meteo.com/v1/forecast"
    "?latitude=44.91394&longitude=9.66852"
    "&current=temperature_2m,apparent_temperature,weather_code,wind_speed_10m"
    "&daily=weather_code,temperature_2m_max,temperature_2m_min,"
    "precipitation_probability_max&forecast_days=6"
    "&timezone=Europe%2FRome"
)

DAYS = ("LUN", "MAR", "MER", "GIO", "VEN", "SAB", "DOM")


def describe_weather(code):
    if code == 0:
        return "", "Sereno"
    if code == 1:
        return "", "Prevalentemente sereno"
    if code == 2:
        return "", "Parzialmente nuvoloso"
    if code == 3:
        return "", "Coperto"
    if code in (45, 48):
        return "", "Nebbia"
    if code in (51, 53, 55, 56, 57):
        return "", "Pioviggine"
    if code in (61, 63, 65, 66, 67, 80, 81, 82):
        return "", "Pioggia"
    if code in (71, 73, 75, 77, 85, 86):
        return "", "Neve"
    if code in (95, 96, 99):
        return "", "Temporale"
    return "", "Condizioni non disponibili"


def emit_error(message):
    print(
        json.dumps(
            {"text": "⚠ Meteo", "tooltip": f"Vigolzone: {message}"},
            ensure_ascii=False,
        )
    )
    print(f"weather.py: {message}", file=sys.stderr)


def main():
    request = Request(URL, headers={"User-Agent": "Waybar weather module"})
    try:
        with urlopen(request, timeout=10) as response:
            data = json.load(response)
    except (OSError, URLError, TimeoutError, json.JSONDecodeError) as error:
        emit_error(f"impossibile recuperare i dati ({error})")
        return

    try:
        current = data["current"]
        temperature = float(current["temperature_2m"])
        feels_like = float(current["apparent_temperature"])
        wind_speed = float(current["wind_speed_10m"])
        weather_code = int(current["weather_code"])
        observation_time = str(current["time"])[-5:]
        daily = data["daily"]
        forecast_lines = []
        for index in range(1, min(6, len(daily["time"]))):
            forecast_date = date.fromisoformat(daily["time"][index])
            day_icon = describe_weather(int(daily["weather_code"][index]))[0]
            minimum = float(daily["temperature_2m_min"][index])
            maximum = float(daily["temperature_2m_max"][index])
            precipitation = daily["precipitation_probability_max"][index]
            forecast_line = (
                f"{day_icon}  {DAYS[forecast_date.weekday()]} "
                f"{forecast_date.day:02d}  "
                f"{minimum:>3.0f}° / {maximum:>2.0f}°C"
            )
            if precipitation is not None:
                forecast_line += f"  ·  pioggia {int(precipitation)}%"
            forecast_lines.append(forecast_line)
    except (KeyError, TypeError, ValueError) as error:
        emit_error(f"risposta meteo non valida ({error})")
        return

    icon, description = describe_weather(weather_code)
    forecast = "\n".join(forecast_lines)
    print(
        json.dumps(
            {
                "text": f"{icon} {temperature:.0f}°C",
                "tooltip": (
                    f"VIGOLZONE, PC  ·  {description.upper()}  ·  "
                    f"{temperature:.0f}°C\n"
                    f"Percepita {feels_like:.1f}°C  ·  "
                    f"Vento {wind_speed:.0f} km/h  ·  "
                    f"Aggiornato {observation_time}\n\n"
                    f"PROSSIMI 5 GIORNI\n{forecast}"
                ),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
