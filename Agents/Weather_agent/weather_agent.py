"""
weather_agent.py
Smart Agriculture Advisor - Weather Agent
Tomorrow.io API for real-time weather data across all 38 Tamil Nadu districts.
"""

from __future__ import annotations
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import os
import requests
from dotenv import load_dotenv

# Load .env from project root (two levels up from this file)
load_dotenv(os.path.join(os.path.dirname(__file__), "..", "..", ".env"))

TOMORROW_API_KEY = os.getenv("TOMORROW_API_KEY", "")
TOMORROW_BASE    = "https://api.tomorrow.io/v4/weather"

# Weather code → human description mapping (Tomorrow.io codes)
WEATHER_CODES: Dict[int, str] = {
    1000: "Clear sky", 1001: "Cloudy", 1100: "Mostly clear", 1101: "Partly cloudy",
    1102: "Mostly cloudy", 2000: "Fog", 2100: "Light fog", 3000: "Light wind",
    3001: "Wind", 3002: "Strong wind", 4000: "Drizzle", 4001: "Rain",
    4200: "Light rain", 4201: "Heavy rain", 5000: "Snow", 5001: "Flurries",
    5100: "Light snow", 5101: "Heavy snow", 6000: "Freezing drizzle",
    6001: "Freezing rain", 6200: "Light freezing rain", 6201: "Heavy freezing rain",
    7000: "Ice pellets", 7101: "Heavy ice pellets", 7102: "Light ice pellets",
    8000: "Thunderstorm", 1026: "Mostly cloudy", 1268: "Heavy rain",
    1292: "Rain showers", 1376: "Rain showers", 1527: "Thunderstorm",
    1526: "Rain showers",
}

# ── Flood risk factors per district ───────────────────────────────────
DISTRICT_FLOOD_FACTORS: Dict[str, Dict[str, Any]] = {
    "Chennai":         {"base_risk": 0.72, "river": True,  "coastal": True,  "elevation": "low",    "flood_history": "high"},
    "Kancheepuram":    {"base_risk": 0.55, "river": True,  "coastal": False, "elevation": "low",    "flood_history": "medium"},
    "Chengalpattu":    {"base_risk": 0.50, "river": True,  "coastal": False, "elevation": "low",    "flood_history": "medium"},
    "Tiruvallur":      {"base_risk": 0.60, "river": True,  "coastal": True,  "elevation": "low",    "flood_history": "high"},
    "Vellore":         {"base_risk": 0.40, "river": True,  "coastal": False, "elevation": "medium", "flood_history": "low"},
    "Ranipet":         {"base_risk": 0.38, "river": True,  "coastal": False, "elevation": "medium", "flood_history": "low"},
    "Tirupattur":      {"base_risk": 0.25, "river": False, "coastal": False, "elevation": "high",   "flood_history": "low"},
    "Tiruvannamalai":  {"base_risk": 0.35, "river": False, "coastal": False, "elevation": "medium", "flood_history": "low"},
    "Villupuram":      {"base_risk": 0.45, "river": True,  "coastal": False, "elevation": "low",    "flood_history": "medium"},
    "Cuddalore":       {"base_risk": 0.68, "river": True,  "coastal": True,  "elevation": "low",    "flood_history": "high"},
    "Kallakurichi":    {"base_risk": 0.38, "river": True,  "coastal": False, "elevation": "medium", "flood_history": "low"},
    "Salem":           {"base_risk": 0.30, "river": True,  "coastal": False, "elevation": "medium", "flood_history": "low"},
    "Namakkal":        {"base_risk": 0.28, "river": False, "coastal": False, "elevation": "medium", "flood_history": "low"},
    "Dharmapuri":      {"base_risk": 0.22, "river": True,  "coastal": False, "elevation": "high",   "flood_history": "low"},
    "Krishnagiri":     {"base_risk": 0.25, "river": True,  "coastal": False, "elevation": "high",   "flood_history": "low"},
    "Erode":           {"base_risk": 0.48, "river": True,  "coastal": False, "elevation": "medium", "flood_history": "medium"},
    "Tiruppur":        {"base_risk": 0.35, "river": True,  "coastal": False, "elevation": "medium", "flood_history": "low"},
    "Coimbatore":      {"base_risk": 0.30, "river": True,  "coastal": False, "elevation": "medium", "flood_history": "low"},
    "Nilgiris":        {"base_risk": 0.55, "river": True,  "coastal": False, "elevation": "high",   "flood_history": "medium"},
    "Karur":           {"base_risk": 0.42, "river": True,  "coastal": False, "elevation": "medium", "flood_history": "medium"},
    "Tiruchirappalli": {"base_risk": 0.50, "river": True,  "coastal": False, "elevation": "low",    "flood_history": "medium"},
    "Perambalur":      {"base_risk": 0.38, "river": True,  "coastal": False, "elevation": "medium", "flood_history": "low"},
    "Ariyalur":        {"base_risk": 0.42, "river": True,  "coastal": False, "elevation": "low",    "flood_history": "medium"},
    "Thanjavur":       {"base_risk": 0.65, "river": True,  "coastal": False, "elevation": "low",    "flood_history": "high"},
    "Tiruvarur":       {"base_risk": 0.70, "river": True,  "coastal": True,  "elevation": "low",    "flood_history": "high"},
    "Nagapattinam":    {"base_risk": 0.80, "river": True,  "coastal": True,  "elevation": "low",    "flood_history": "high"},
    "Mayiladuthurai":  {"base_risk": 0.65, "river": True,  "coastal": False, "elevation": "low",    "flood_history": "high"},
    "Pudukkottai":     {"base_risk": 0.40, "river": True,  "coastal": False, "elevation": "medium", "flood_history": "low"},
    "Sivaganga":       {"base_risk": 0.38, "river": False, "coastal": False, "elevation": "medium", "flood_history": "low"},
    "Ramanathapuram":  {"base_risk": 0.55, "river": False, "coastal": True,  "elevation": "low",    "flood_history": "medium"},
    "Madurai":         {"base_risk": 0.45, "river": True,  "coastal": False, "elevation": "medium", "flood_history": "medium"},
    "Dindigul":        {"base_risk": 0.30, "river": True,  "coastal": False, "elevation": "medium", "flood_history": "low"},
    "Theni":           {"base_risk": 0.35, "river": True,  "coastal": False, "elevation": "medium", "flood_history": "low"},
    "Virudhunagar":    {"base_risk": 0.32, "river": False, "coastal": False, "elevation": "medium", "flood_history": "low"},
    "Tirunelveli":     {"base_risk": 0.48, "river": True,  "coastal": False, "elevation": "medium", "flood_history": "medium"},
    "Tenkasi":         {"base_risk": 0.50, "river": True,  "coastal": False, "elevation": "medium", "flood_history": "medium"},
    "Thoothukudi":     {"base_risk": 0.60, "river": False, "coastal": True,  "elevation": "low",    "flood_history": "medium"},
    "Kanyakumari":     {"base_risk": 0.65, "river": True,  "coastal": True,  "elevation": "low",    "flood_history": "high"},
}

# ── District annual rainfall reference (mm) ───────────────────────────
DISTRICT_ANNUAL_RAIN: Dict[str, int] = {
    "Chennai": 1400, "Kancheepuram": 1200, "Chengalpattu": 1250, "Tiruvallur": 1100,
    "Vellore": 950,  "Ranipet": 920,       "Tirupattur": 900,    "Tiruvannamalai": 980,
    "Villupuram": 1050, "Cuddalore": 1300, "Kallakurichi": 1000, "Salem": 880,
    "Namakkal": 900,  "Dharmapuri": 820,   "Krishnagiri": 850,   "Erode": 700,
    "Tiruppur": 680,  "Coimbatore": 650,   "Nilgiris": 2200,     "Karur": 780,
    "Tiruchirappalli": 840, "Perambalur": 820, "Ariyalur": 830,  "Thanjavur": 1100,
    "Tiruvarur": 1150, "Nagapattinam": 1400, "Mayiladuthurai": 1200, "Pudukkottai": 860,
    "Sivaganga": 880, "Ramanathapuram": 780, "Madurai": 850,     "Dindigul": 820,
    "Theni": 900,     "Virudhunagar": 780,  "Tirunelveli": 680,  "Tenkasi": 1100,
    "Thoothukudi": 650, "Kanyakumari": 1700,
}

# ── District soil moisture reference (%) ─────────────────────────────
DISTRICT_SOIL_MOISTURE: Dict[str, int] = {
    "Chennai": 38, "Kancheepuram": 40, "Chengalpattu": 39, "Tiruvallur": 37,
    "Vellore": 35, "Ranipet": 34,      "Tirupattur": 33,   "Tiruvannamalai": 36,
    "Villupuram": 38, "Cuddalore": 42, "Kallakurichi": 37, "Salem": 33,
    "Namakkal": 34, "Dharmapuri": 30,  "Krishnagiri": 31,  "Erode": 32,
    "Tiruppur": 31, "Coimbatore": 30,  "Nilgiris": 65,     "Karur": 34,
    "Tiruchirappalli": 35, "Perambalur": 34, "Ariyalur": 35, "Thanjavur": 45,
    "Tiruvarur": 46, "Nagapattinam": 48, "Mayiladuthurai": 46, "Pudukkottai": 36,
    "Sivaganga": 37, "Ramanathapuram": 35, "Madurai": 34,  "Dindigul": 33,
    "Theni": 35,    "Virudhunagar": 33,  "Tirunelveli": 34, "Tenkasi": 42,
    "Thoothukudi": 36, "Kanyakumari": 55,
}

# ── District crop stage reference ─────────────────────────────────────
DISTRICT_CROP_STAGE: Dict[str, str] = {
    "Chennai": "Vegetative", "Kancheepuram": "Flowering", "Chengalpattu": "Vegetative",
    "Tiruvallur": "Seedling", "Vellore": "Vegetative", "Ranipet": "Seedling",
    "Tirupattur": "Seedling", "Tiruvannamalai": "Vegetative", "Villupuram": "Vegetative",
    "Cuddalore": "Flowering", "Kallakurichi": "Vegetative", "Salem": "Seedling",
    "Namakkal": "Seedling", "Dharmapuri": "Seedling", "Krishnagiri": "Seedling",
    "Erode": "Vegetative", "Tiruppur": "Vegetative", "Coimbatore": "Vegetative",
    "Nilgiris": "Flowering", "Karur": "Vegetative", "Tiruchirappalli": "Vegetative",
    "Perambalur": "Vegetative", "Ariyalur": "Vegetative", "Thanjavur": "Flowering",
    "Tiruvarur": "Flowering", "Nagapattinam": "Flowering", "Mayiladuthurai": "Flowering",
    "Pudukkottai": "Vegetative", "Sivaganga": "Vegetative", "Ramanathapuram": "Vegetative",
    "Madurai": "Vegetative", "Dindigul": "Vegetative", "Theni": "Vegetative",
    "Virudhunagar": "Vegetative", "Tirunelveli": "Vegetative", "Tenkasi": "Flowering",
    "Thoothukudi": "Vegetative", "Kanyakumari": "Flowering",
}


class WeatherAgent:

    def __init__(self, api_key: Optional[str] = None) -> None:
        self.api_key = api_key or TOMORROW_API_KEY
        self.session = requests.Session()

    # ── Core analyze ──────────────────────────────────────────────────

    def analyze(self, city: str, crop_stage: str = None, soil_moisture: float = None) -> Dict[str, Any]:
        city_key      = city.title()
        current       = self.get_current_weather(city_key)
        forecast      = self.get_forecast(city_key)
        crop_stage    = crop_stage    or DISTRICT_CROP_STAGE.get(city_key, "Vegetative")
        soil_moisture = soil_moisture or DISTRICT_SOIL_MOISTURE.get(city_key, 40)

        et         = self._calc_et(current["temperature"], current["humidity"], current["wind_speed"], current["pressure"])
        irrigation = self._irrigation_advice(crop_stage, soil_moisture, et, forecast)
        alerts     = self._detect_alerts(current, forecast)

        return {
            "generated_at":      datetime.now(timezone.utc).isoformat(),
            "city":              city_key,
            "current_weather":   current,
            "forecast":          forecast,
            "irrigation_advice": irrigation,
            "alerts":            alerts,
            "district_info": {
                "annual_rainfall_mm":  DISTRICT_ANNUAL_RAIN.get(city_key, 900),
                "typical_crop_stage":  DISTRICT_CROP_STAGE.get(city_key, "Vegetative"),
            },
        }

    # ── Tomorrow.io: current weather ─────────────────────────────────

    def get_current_weather(self, city: str) -> Dict[str, Any]:
        try:
            r = self.session.get(
                f"{TOMORROW_BASE}/realtime",
                params={"location": f"{city}, Tamil Nadu, India",
                        "apikey": self.api_key, "units": "metric"},
                timeout=10,
            )
            r.raise_for_status()
            v = r.json()["data"]["values"]
            code = v.get("weatherCode", 1000)
            return {
                "temperature":      round(v["temperature"], 1),
                "feels_like":       round(v.get("temperatureApparent", v["temperature"]), 1),
                "humidity":         int(v["humidity"]),
                "pressure":         round(v["pressureSeaLevel"], 1),
                "wind_speed":       round(v["windSpeed"], 1),
                "wind_gust":        round(v.get("windGust", v["windSpeed"]), 1),
                "description":      WEATHER_CODES.get(code, "Partly cloudy"),
                "rain_intensity":   round(v.get("rainIntensity", 0), 2),
                "precip_prob":      int(v.get("precipitationProbability", 0)),
                "visibility":       round(v.get("visibility", 10), 1),
                "uv_index":         int(v.get("uvIndex", 0)),
                "cloud_cover":      int(v.get("cloudCover", 0)),
            }
        except Exception as exc:
            print(f"[WeatherAgent] realtime error: {exc}")
            return self._fallback_current(city)

    # ── Tomorrow.io: 7-day daily forecast ────────────────────────────

    def get_forecast(self, city: str) -> List[Dict[str, Any]]:
        try:
            r = self.session.get(
                f"{TOMORROW_BASE}/forecast",
                params={"location": f"{city}, Tamil Nadu, India",
                        "apikey": self.api_key, "units": "metric",
                        "timesteps": "1d"},
                timeout=10,
            )
            r.raise_for_status()
            days = r.json()["timelines"]["daily"][:7]
            result = []
            for d in days:
                v    = d["values"]
                code = v.get("weatherCodeMax", 1000)
                date = d["time"][:10]
                result.append({
                    "datetime":      date,
                    "temperature":   round(v["temperatureAvg"], 1),
                    "temp_max":      round(v["temperatureMax"], 1),
                    "temp_min":      round(v["temperatureMin"], 1),
                    "humidity":      int(v["humidityAvg"]),
                    "rain":          round(v.get("rainAccumulationSum", 0), 1),
                    "precip_prob":   round(v.get("precipitationProbabilityAvg", 0), 1),
                    "wind_speed":    round(v["windSpeedAvg"], 1),
                    "wind_gust":     round(v.get("windGustAvg", v["windSpeedAvg"]), 1),
                    "description":   WEATHER_CODES.get(code, "Partly cloudy"),
                    "uv_index":      int(v.get("uvIndexMax", 0)),
                    "et":            round(v.get("evapotranspirationSum", 0), 2),
                })
            return result
        except Exception as exc:
            print(f"[WeatherAgent] forecast error: {exc}")
            return self._fallback_forecast(city)

    # ── Rain prediction (live data) ───────────────────────────────────

    def predict_rainfall(self, city: str) -> Dict[str, Any]:
        city_key = city.title()
        current  = self.get_current_weather(city_key)
        forecast = self.get_forecast(city_key)

        total_rain   = sum(d["rain"] for d in forecast)
        rainy_days   = sum(1 for d in forecast if d["rain"] > 0)
        peak         = max(forecast, key=lambda x: x["rain"])
        avg_prob     = round(sum(d["precip_prob"] for d in forecast) / len(forecast), 1)
        annual_rain  = DISTRICT_ANNUAL_RAIN.get(city_key, 900)

        daily = []
        for d in forecast:
            intensity = "Heavy" if d["rain"] > 15 else "Moderate" if d["rain"] > 5 else "Light" if d["rain"] > 0 else "None"
            daily.append({
                "day":          d["datetime"],
                "probability":  d["precip_prob"],
                "expected_mm":  d["rain"],
                "intensity":    intensity,
                "description":  d["description"],
                "temp_max":     d["temp_max"],
                "temp_min":     d["temp_min"],
            })

        return {
            "city":                     city_key,
            "current_rain_intensity":   current["rain_intensity"],
            "current_precip_prob":      current["precip_prob"],
            "current_condition":        current["description"],
            "overall_rain_probability": avg_prob,
            "total_expected_mm":        round(total_rain, 1),
            "rainy_days_in_7":          rainy_days,
            "peak_rain_day":            peak["datetime"],
            "peak_rain_mm":             peak["rain"],
            "annual_rainfall_mm":       annual_rain,
            "daily_forecast":           daily,
        }

    # ── Flood risk (live data + geography) ───────────────────────────

    def predict_flood_risk(self, city: str) -> Dict[str, Any]:
        city_key     = city.title()
        current      = self.get_current_weather(city_key)
        forecast     = self.get_forecast(city_key)
        factors      = DISTRICT_FLOOD_FACTORS.get(city_key, {"base_risk": 0.40, "river": False, "coastal": False, "elevation": "medium", "flood_history": "low"})
        soil_moisture = DISTRICT_SOIL_MOISTURE.get(city_key, 40)

        total_rain    = sum(d["rain"] for d in forecast)
        current_rain  = current["rain_intensity"]   # mm/hr right now
        current_prob  = current["precip_prob"]

        # Score components (total max = 100)
        base_score    = factors["base_risk"] * 40           # max 40
        rain_score    = min(total_rain / 80 * 25, 25)       # max 25 — 7-day forecast rain
        live_score    = min(current_rain / 5 * 10, 10)      # max 10 — current rain intensity
        soil_score    = min(soil_moisture / 100 * 10, 10)   # max 10 — soil saturation
        river_score   = 8  if factors["river"]   else 0
        coast_score   = 7  if factors["coastal"] else 0

        flood_pct = round(min(base_score + rain_score + live_score + soil_score + river_score + coast_score, 100), 1)

        if flood_pct >= 70:   level, color = "High",     "danger"
        elif flood_pct >= 45: level, color = "Moderate", "warning"
        elif flood_pct >= 20: level, color = "Low",      "caution"
        else:                 level, color = "Minimal",  "safe"

        contributors = []
        if current_rain > 0:                           contributors.append(f"Active rainfall right now — {current_rain} mm/hr")
        if current_prob > 50:                          contributors.append(f"High current precipitation probability ({current_prob}%)")
        if factors["coastal"]:                         contributors.append("Coastal location — storm surge risk")
        if factors["river"]:                           contributors.append("River proximity — overflow risk")
        if factors["elevation"] == "low":              contributors.append("Low elevation — poor drainage")
        if soil_moisture > 50:                         contributors.append(f"High soil saturation ({soil_moisture}%)")
        if total_rain > 30:                            contributors.append(f"Heavy 7-day forecast rain ({round(total_rain,1)} mm)")
        if factors["flood_history"] == "high":         contributors.append("Historical high flood frequency")
        if not contributors:                           contributors.append("No major flood risk factors identified")

        if flood_pct >= 70:
            crop_impact = "Severe — evacuate low-lying fields, harvest immediately if possible"
        elif flood_pct >= 45:
            crop_impact = "Moderate — improve field drainage, avoid sowing in low areas"
        elif flood_pct >= 20:
            crop_impact = "Minor — monitor water levels, ensure drainage channels are clear"
        else:
            crop_impact = "Negligible — normal farming operations can continue"

        return {
            "city":                  city_key,
            "flood_risk_pct":        flood_pct,
            "risk_level":            level,
            "risk_color":            color,
            "current_rain_intensity": current_rain,
            "current_precip_prob":   current_prob,
            "current_condition":     current["description"],
            "forecast_rain_7d_mm":   round(total_rain, 1),
            "soil_moisture_pct":     soil_moisture,
            "coastal":               factors["coastal"],
            "river_proximity":       factors["river"],
            "elevation":             factors["elevation"],
            "flood_history":         factors["flood_history"],
            "contributing_factors":  contributors,
            "crop_impact":           crop_impact,
        }

    # ── Helpers ───────────────────────────────────────────────────────

    def _calc_et(self, temp, humidity, wind, pressure) -> float:
        et = 0.408 * temp + wind * 0.12 - humidity * 0.015 + (pressure - 1000) * 0.01
        return round(max(et, 0.5), 2)

    def _irrigation_advice(self, crop_stage, soil_moisture, et, forecast) -> Dict[str, Any]:
        expected_rain = sum(d["rain"] for d in forecast)
        wr = et
        stage = crop_stage.lower()
        if stage == "seedling":    wr *= 1.25
        elif stage == "flowering": wr *= 1.35
        elif stage == "fruiting":  wr *= 1.15

        if soil_moisture < 30:       advice = "Immediate irrigation recommended."
        elif soil_moisture < 50:     advice = "Moderate irrigation recommended."
        elif expected_rain > 20:     advice = "Rain expected. Delay irrigation."
        else:                        advice = "Current moisture is sufficient."

        return {
            "crop_stage":    crop_stage,
            "soil_moisture": soil_moisture,
            "estimated_evapotranspiration_mm_day": round(wr, 2),
            "expected_rain_mm": round(expected_rain, 2),
            "recommendation": advice,
        }

    def _detect_alerts(self, current, forecast) -> List[str]:
        alerts = []
        total_rain = sum(d["rain"] for d in forecast)
        if current["temperature"] >= 40:    alerts.append("🔥 Heat Wave Warning")
        if current["temperature"] <= 2:     alerts.append("❄️ Frost Warning")
        if current["rain_intensity"] > 7.5: alerts.append("🌧️ Heavy Rain Currently Falling")
        if total_rain >= 50:                alerts.append("🌧️ Heavy Rain Warning — 7-day forecast")
        if current["wind_speed"] >= 15:     alerts.append("💨 High Wind Alert")
        if current["wind_gust"] >= 20:      alerts.append("💨 Strong Wind Gust Alert")
        if current["humidity"] >= 90:       alerts.append("💧 Very High Humidity Alert")
        if current["uv_index"] >= 8:        alerts.append("☀️ High UV Index Alert")
        if not alerts:                      alerts.append("✅ No extreme weather detected.")
        return alerts

    # ── Fallback (if API fails) ───────────────────────────────────────

    @staticmethod
    def _fallback_current(city: str) -> Dict[str, Any]:
        return {
            "temperature": 30.0, "feels_like": 34.0, "humidity": 65,
            "pressure": 1010.0, "wind_speed": 3.5, "wind_gust": 5.0,
            "description": "Data unavailable", "rain_intensity": 0,
            "precip_prob": 0, "visibility": 10.0, "uv_index": 5, "cloud_cover": 50,
        }

    @staticmethod
    def _fallback_forecast(city: str) -> List[Dict[str, Any]]:
        return [
            {"datetime": f"Day {i}", "temperature": 30.0, "temp_max": 33.0,
             "temp_min": 27.0, "humidity": 65, "rain": 0.0, "precip_prob": 10.0,
             "wind_speed": 3.5, "wind_gust": 5.0, "description": "Data unavailable",
             "uv_index": 5, "et": 4.0}
            for i in range(1, 8)
        ]

    def list_districts(self) -> List[str]:
        return sorted(DISTRICT_FLOOD_FACTORS.keys())
