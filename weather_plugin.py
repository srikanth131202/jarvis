"""
plugins/weather_plugin.py — Weather Plugin
Fetches real-time weather via Open-Meteo (free, no API key needed).
"""

import urllib.request
import json
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from plugins.plugin_base import JarvisPlugin, PluginResult
from utils.logger import log

# Default city coordinates (override in config or via geocoding)
DEFAULT_LAT  = 13.0827   # Chennai, India  ← update to your location
DEFAULT_LON  = 80.2707

WMO_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Foggy", 48: "Icy fog",
    51: "Light drizzle", 53: "Moderate drizzle", 55: "Dense drizzle",
    61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
    71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow",
    80: "Rain showers", 81: "Moderate showers", 82: "Violent showers",
    95: "Thunderstorm", 96: "Thunderstorm with hail",
}


class WeatherPlugin(JarvisPlugin):
    name        = "weather"
    description = "Real-time weather via Open-Meteo (no API key required)"
    triggers    = ["weather", "temperature", "forecast", "rain", "sunny", "humid"]
    version     = "1.0.0"
    author      = "Jarvis System"

    def handle(self, user_input: str, params: dict) -> PluginResult:
        lat = params.get("lat", DEFAULT_LAT)
        lon = params.get("lon", DEFAULT_LON)

        try:
            data = self._fetch(lat, lon)
            speech, display = self._format(data)
            return PluginResult(speech=speech, data=data, display=display)
        except Exception as e:
            log(f"WeatherPlugin error: {e}")
            return PluginResult(
                speech="I'm unable to fetch weather data right now, Sir.",
                success=False,
            )

    def _fetch(self, lat: float, lon: float) -> dict:
        url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}"
            f"&current=temperature_2m,relative_humidity_2m,"
            f"apparent_temperature,wind_speed_10m,weathercode"
            f"&wind_speed_unit=kmh&timezone=auto"
        )
        with urllib.request.urlopen(url, timeout=5) as resp:
            return json.loads(resp.read())

    def _format(self, data: dict) -> tuple[str, str]:
        c    = data["current"]
        temp = c["temperature_2m"]
        feel = c["apparent_temperature"]
        hum  = c["relative_humidity_2m"]
        wind = c["wind_speed_10m"]
        code = c.get("weathercode", 0)
        cond = WMO_CODES.get(code, "Unknown conditions")

        speech = (
            f"{cond}. Temperature is {temp}°C, "
            f"feels like {feel}°C. "
            f"Humidity {hum}%, wind {wind} km/h."
        )
        display = (
            f"🌡️  {temp}°C (feels {feel}°C) | "
            f"💧 {hum}% | 💨 {wind} km/h | {cond}"
        )
        return speech, display
