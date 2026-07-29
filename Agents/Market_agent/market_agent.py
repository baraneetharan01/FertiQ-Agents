"""
market_agent.py
Smart Agriculture Advisor - Market Price Agent
Covers all 38 Tamil Nadu districts × 10 crops
"""

from __future__ import annotations
from datetime import datetime, timedelta
from statistics import mean
from typing import Any, Dict, List


class MarketPriceAgent:

    def __init__(self) -> None:
        self.mandi_database = self._load_mandi_database()

    # ── Public API ─────────────────────────────────────────────────────

    def analyze(self, crop: str, district: str = None) -> Dict[str, Any]:
        crop = crop.lower()
        if crop not in self._all_crops():
            raise KeyError(crop)

        db = self._filter_db(district)
        current_prices = self.get_current_prices(crop, db)
        predictions    = self.predict_price_trend(crop, db)
        selling_advice = self.get_selling_advice(predictions)
        comparison     = self.compare_mandis(crop, db)

        return {
            "generated_at":   datetime.now().isoformat(),
            "crop":           crop,
            "district_filter": district,
            "current_prices": current_prices,
            "predictions":    predictions,
            "selling_advice": selling_advice,
            "mandi_comparison": comparison,
        }

    def _all_crops(self):
        first = next(iter(self.mandi_database.values()))
        return list(first.keys())

    def _filter_db(self, district):
        if not district:
            return self.mandi_database
        key = district.strip().title()
        return {k: v for k, v in self.mandi_database.items() if k == key} or self.mandi_database

    # ── Database ───────────────────────────────────────────────────────

    @staticmethod
    def _load_mandi_database() -> Dict[str, Dict[str, List[float]]]:
        """
        All 38 Tamil Nadu districts.
        10 crops: rice, wheat, maize, soybean, pulses,
                  cotton, sugarcane, groundnut, turmeric, banana
        Prices in ₹/quintal (last 10 observations, slight upward trend).
        """
        def s(base, step=8, noise=None):
            """Generate 10-point price series from base."""
            import random
            random.seed(base)
            prices = []
            v = base
            for i in range(10):
                v += step + (random.randint(-3, 6) if noise is None else noise)
                prices.append(round(v))
            return prices

        return {
            # ── Delta / Cauvery belt ──────────────────────────────────
            "Thanjavur": {
                "rice": s(2440, 12), "wheat": s(1990, 10), "maize": s(1760, 9),
                "soybean": s(4210, 13), "pulses": s(6200, 16),
                "cotton": s(6800, 18), "sugarcane": s(3200, 8),
                "groundnut": s(5500, 14), "turmeric": s(7800, 20), "banana": s(2200, 10),
            },
            "Tiruvarur": {
                "rice": s(2420, 11), "wheat": s(1980, 9), "maize": s(1750, 8),
                "soybean": s(4190, 12), "pulses": s(6180, 15),
                "cotton": s(6750, 17), "sugarcane": s(3180, 7),
                "groundnut": s(5480, 13), "turmeric": s(7750, 19), "banana": s(2180, 9),
            },
            "Nagapattinam": {
                "rice": s(2410, 11), "wheat": s(1970, 9), "maize": s(1740, 8),
                "soybean": s(4180, 12), "pulses": s(6160, 15),
                "cotton": s(6720, 16), "sugarcane": s(3160, 7),
                "groundnut": s(5460, 13), "turmeric": s(7720, 18), "banana": s(2160, 9),
            },
            "Mayiladuthurai": {
                "rice": s(2430, 12), "wheat": s(1985, 10), "maize": s(1755, 9),
                "soybean": s(4200, 13), "pulses": s(6190, 16),
                "cotton": s(6770, 17), "sugarcane": s(3190, 8),
                "groundnut": s(5490, 14), "turmeric": s(7760, 19), "banana": s(2190, 10),
            },
            # ── Chennai Metro ─────────────────────────────────────────
            "Chennai": {
                "rice": s(2350, 10), "wheat": s(2050, 9), "maize": s(1820, 8),
                "soybean": s(4150, 12), "pulses": s(6120, 14),
                "cotton": s(6900, 18), "sugarcane": s(3300, 9),
                "groundnut": s(5600, 15), "turmeric": s(8000, 22), "banana": s(2300, 11),
            },
            "Kancheepuram": {
                "rice": s(2340, 10), "wheat": s(2040, 9), "maize": s(1810, 8),
                "soybean": s(4140, 11), "pulses": s(6100, 14),
                "cotton": s(6880, 17), "sugarcane": s(3280, 8),
                "groundnut": s(5580, 14), "turmeric": s(7980, 21), "banana": s(2280, 10),
            },
            "Chengalpattu": {
                "rice": s(2345, 10), "wheat": s(2045, 9), "maize": s(1815, 8),
                "soybean": s(4145, 11), "pulses": s(6110, 14),
                "cotton": s(6890, 17), "sugarcane": s(3290, 8),
                "groundnut": s(5590, 14), "turmeric": s(7990, 21), "banana": s(2290, 10),
            },
            "Tiruvallur": {
                "rice": s(2330, 10), "wheat": s(2030, 9), "maize": s(1800, 8),
                "soybean": s(4130, 11), "pulses": s(6090, 13),
                "cotton": s(6860, 17), "sugarcane": s(3260, 8),
                "groundnut": s(5560, 14), "turmeric": s(7960, 20), "banana": s(2260, 10),
            },
            # ── Trichy / Central ─────────────────────────────────────
            "Tiruchirappalli": {
                "rice": s(2390, 11), "wheat": s(2015, 9), "maize": s(1800, 8),
                "soybean": s(4190, 12), "pulses": s(6160, 15),
                "cotton": s(6820, 17), "sugarcane": s(3220, 8),
                "groundnut": s(5520, 13), "turmeric": s(7820, 20), "banana": s(2220, 10),
            },
            "Perambalur": {
                "rice": s(2370, 10), "wheat": s(2000, 9), "maize": s(1785, 8),
                "soybean": s(4170, 12), "pulses": s(6140, 14),
                "cotton": s(6800, 16), "sugarcane": s(3200, 7),
                "groundnut": s(5500, 13), "turmeric": s(7800, 19), "banana": s(2200, 9),
            },
            "Ariyalur": {
                "rice": s(2360, 10), "wheat": s(1995, 9), "maize": s(1780, 8),
                "soybean": s(4165, 11), "pulses": s(6130, 14),
                "cotton": s(6790, 16), "sugarcane": s(3190, 7),
                "groundnut": s(5490, 13), "turmeric": s(7790, 19), "banana": s(2190, 9),
            },
            "Karur": {
                "rice": s(2380, 11), "wheat": s(2010, 9), "maize": s(1795, 8),
                "soybean": s(4185, 12), "pulses": s(6155, 15),
                "cotton": s(6810, 17), "sugarcane": s(3210, 8),
                "groundnut": s(5510, 13), "turmeric": s(7810, 20), "banana": s(2210, 10),
            },
            # ── Coimbatore / Western ──────────────────────────────────
            "Coimbatore": {
                "rice": s(2400, 11), "wheat": s(2060, 10), "maize": s(1850, 9),
                "soybean": s(4220, 13), "pulses": s(6220, 16),
                "cotton": s(7000, 20), "sugarcane": s(3350, 10),
                "groundnut": s(5650, 15), "turmeric": s(8100, 22), "banana": s(2350, 11),
            },
            "Tiruppur": {
                "rice": s(2395, 11), "wheat": s(2055, 10), "maize": s(1845, 9),
                "soybean": s(4215, 13), "pulses": s(6215, 16),
                "cotton": s(6990, 20), "sugarcane": s(3340, 10),
                "groundnut": s(5640, 15), "turmeric": s(8090, 22), "banana": s(2340, 11),
            },
            "Erode": {
                "rice": s(2385, 11), "wheat": s(2045, 10), "maize": s(1835, 9),
                "soybean": s(4205, 13), "pulses": s(6205, 16),
                "cotton": s(6970, 19), "sugarcane": s(3320, 9),
                "groundnut": s(5620, 15), "turmeric": s(8200, 25), "banana": s(2320, 11),
            },
            "Nilgiris": {
                "rice": s(2450, 12), "wheat": s(2100, 11), "maize": s(1900, 10),
                "soybean": s(4280, 14), "pulses": s(6280, 17),
                "cotton": s(7050, 20), "sugarcane": s(3400, 10),
                "groundnut": s(5700, 16), "turmeric": s(8300, 25), "banana": s(2400, 12),
            },
            # ── Salem / Namakkal ──────────────────────────────────────
            "Salem": {
                "rice": s(2375, 10), "wheat": s(2020, 9), "maize": s(1810, 8),
                "soybean": s(4175, 12), "pulses": s(6150, 15),
                "cotton": s(6850, 17), "sugarcane": s(3250, 8),
                "groundnut": s(5530, 14), "turmeric": s(7850, 20), "banana": s(2250, 10),
            },
            "Namakkal": {
                "rice": s(2365, 10), "wheat": s(2010, 9), "maize": s(1800, 8),
                "soybean": s(4165, 12), "pulses": s(6140, 14),
                "cotton": s(6830, 17), "sugarcane": s(3230, 8),
                "groundnut": s(5510, 13), "turmeric": s(7830, 20), "banana": s(2230, 10),
            },
            "Dharmapuri": {
                "rice": s(2355, 10), "wheat": s(2000, 9), "maize": s(1790, 8),
                "soybean": s(4155, 11), "pulses": s(6130, 14),
                "cotton": s(6810, 16), "sugarcane": s(3210, 7),
                "groundnut": s(5490, 13), "turmeric": s(7810, 19), "banana": s(2210, 9),
            },
            "Krishnagiri": {
                "rice": s(2360, 10), "wheat": s(2005, 9), "maize": s(1795, 8),
                "soybean": s(4160, 11), "pulses": s(6135, 14),
                "cotton": s(6820, 16), "sugarcane": s(3220, 7),
                "groundnut": s(5500, 13), "turmeric": s(7820, 19), "banana": s(2220, 9),
            },
            # ── Madurai / South Central ───────────────────────────────
            "Madurai": {
                "rice": s(2410, 11), "wheat": s(2030, 10), "maize": s(1820, 9),
                "soybean": s(4200, 13), "pulses": s(6200, 16),
                "cotton": s(6950, 19), "sugarcane": s(3300, 9),
                "groundnut": s(5580, 14), "turmeric": s(7900, 21), "banana": s(2300, 11),
            },
            "Dindigul": {
                "rice": s(2400, 11), "wheat": s(2025, 10), "maize": s(1815, 9),
                "soybean": s(4195, 12), "pulses": s(6195, 15),
                "cotton": s(6940, 18), "sugarcane": s(3290, 9),
                "groundnut": s(5570, 14), "turmeric": s(7890, 21), "banana": s(2290, 11),
            },
            "Theni": {
                "rice": s(2395, 11), "wheat": s(2020, 10), "maize": s(1810, 9),
                "soybean": s(4190, 12), "pulses": s(6190, 15),
                "cotton": s(6930, 18), "sugarcane": s(3280, 9),
                "groundnut": s(5560, 14), "turmeric": s(7880, 21), "banana": s(2280, 11),
            },
            "Virudhunagar": {
                "rice": s(2405, 11), "wheat": s(2028, 10), "maize": s(1818, 9),
                "soybean": s(4198, 12), "pulses": s(6198, 15),
                "cotton": s(6945, 18), "sugarcane": s(3295, 9),
                "groundnut": s(5575, 14), "turmeric": s(7895, 21), "banana": s(2295, 11),
            },
            # ── Tirunelveli / Deep South ──────────────────────────────
            "Tirunelveli": {
                "rice": s(2420, 11), "wheat": s(2035, 10), "maize": s(1825, 9),
                "soybean": s(4205, 13), "pulses": s(6205, 16),
                "cotton": s(6960, 19), "sugarcane": s(3310, 9),
                "groundnut": s(5590, 15), "turmeric": s(7910, 21), "banana": s(2310, 11),
            },
            "Tenkasi": {
                "rice": s(2415, 11), "wheat": s(2032, 10), "maize": s(1822, 9),
                "soybean": s(4202, 13), "pulses": s(6202, 16),
                "cotton": s(6955, 19), "sugarcane": s(3305, 9),
                "groundnut": s(5585, 15), "turmeric": s(7905, 21), "banana": s(2305, 11),
            },
            "Kanyakumari": {
                "rice": s(2430, 12), "wheat": s(2040, 10), "maize": s(1830, 9),
                "soybean": s(4210, 13), "pulses": s(6210, 16),
                "cotton": s(6970, 19), "sugarcane": s(3320, 9),
                "groundnut": s(5600, 15), "turmeric": s(7920, 22), "banana": s(2320, 12),
            },
            # ── Vellore / North ───────────────────────────────────────
            "Vellore": {
                "rice": s(2340, 10), "wheat": s(2035, 9), "maize": s(1805, 8),
                "soybean": s(4145, 11), "pulses": s(6115, 14),
                "cotton": s(6870, 17), "sugarcane": s(3270, 8),
                "groundnut": s(5570, 14), "turmeric": s(7970, 20), "banana": s(2270, 10),
            },
            "Ranipet": {
                "rice": s(2335, 10), "wheat": s(2030, 9), "maize": s(1800, 8),
                "soybean": s(4140, 11), "pulses": s(6110, 14),
                "cotton": s(6860, 17), "sugarcane": s(3260, 8),
                "groundnut": s(5560, 14), "turmeric": s(7960, 20), "banana": s(2260, 10),
            },
            "Tirupattur": {
                "rice": s(2338, 10), "wheat": s(2033, 9), "maize": s(1803, 8),
                "soybean": s(4143, 11), "pulses": s(6113, 14),
                "cotton": s(6865, 17), "sugarcane": s(3265, 8),
                "groundnut": s(5565, 14), "turmeric": s(7965, 20), "banana": s(2265, 10),
            },
            "Tiruvannamalai": {
                "rice": s(2345, 10), "wheat": s(2038, 9), "maize": s(1808, 8),
                "soybean": s(4148, 11), "pulses": s(6118, 14),
                "cotton": s(6875, 17), "sugarcane": s(3275, 8),
                "groundnut": s(5575, 14), "turmeric": s(7975, 20), "banana": s(2275, 10),
            },
            # ── Villupuram / Cuddalore ────────────────────────────────
            "Villupuram": {
                "rice": s(2355, 10), "wheat": s(2000, 9), "maize": s(1790, 8),
                "soybean": s(4155, 11), "pulses": s(6125, 14),
                "cotton": s(6840, 16), "sugarcane": s(3240, 8),
                "groundnut": s(5520, 13), "turmeric": s(7840, 19), "banana": s(2240, 9),
            },
            "Cuddalore": {
                "rice": s(2360, 10), "wheat": s(2005, 9), "maize": s(1795, 8),
                "soybean": s(4160, 11), "pulses": s(6130, 14),
                "cotton": s(6845, 16), "sugarcane": s(3245, 8),
                "groundnut": s(5525, 13), "turmeric": s(7845, 19), "banana": s(2245, 9),
            },
            "Kallakurichi": {
                "rice": s(2350, 10), "wheat": s(1998, 9), "maize": s(1788, 8),
                "soybean": s(4152, 11), "pulses": s(6122, 14),
                "cotton": s(6835, 16), "sugarcane": s(3238, 7),
                "groundnut": s(5518, 13), "turmeric": s(7838, 19), "banana": s(2238, 9),
            },
            # ── Pudukkottai / Sivaganga ───────────────────────────────
            "Pudukkottai": {
                "rice": s(2380, 11), "wheat": s(2010, 9), "maize": s(1795, 8),
                "soybean": s(4180, 12), "pulses": s(6155, 15),
                "cotton": s(6860, 17), "sugarcane": s(3260, 8),
                "groundnut": s(5540, 13), "turmeric": s(7860, 20), "banana": s(2260, 10),
            },
            "Sivaganga": {
                "rice": s(2385, 11), "wheat": s(2015, 9), "maize": s(1800, 8),
                "soybean": s(4185, 12), "pulses": s(6160, 15),
                "cotton": s(6865, 17), "sugarcane": s(3265, 8),
                "groundnut": s(5545, 13), "turmeric": s(7865, 20), "banana": s(2265, 10),
            },
            "Ramanathapuram": {
                "rice": s(2390, 11), "wheat": s(2018, 9), "maize": s(1803, 8),
                "soybean": s(4188, 12), "pulses": s(6163, 15),
                "cotton": s(6870, 17), "sugarcane": s(3268, 8),
                "groundnut": s(5548, 13), "turmeric": s(7868, 20), "banana": s(2268, 10),
            },
            # ── Thoothukudi / Tirupur ─────────────────────────────────
            "Thoothukudi": {
                "rice": s(2415, 11), "wheat": s(2033, 10), "maize": s(1823, 9),
                "soybean": s(4203, 13), "pulses": s(6203, 16),
                "cotton": s(6958, 19), "sugarcane": s(3308, 9),
                "groundnut": s(5588, 15), "turmeric": s(7908, 21), "banana": s(2308, 11),
            },
        }

    # ── Core methods ───────────────────────────────────────────────────

    def get_current_prices(self, crop: str, db: dict) -> Dict[str, Dict[str, float]]:
        results = {}
        for mandi, crops in db.items():
            h = crops[crop]
            trend = ((h[-1] - h[-2]) / h[-2]) * 100
            results[mandi] = {"price": h[-1], "trend_percent": round(trend, 2)}
        return results

    def predict_price_trend(self, crop: str, db: dict) -> Dict[str, Any]:
        predictions = {}
        for mandi, crops in db.items():
            h = crops[crop]
            avg_growth = mean([h[i] - h[i-1] for i in range(1, len(h))])
            latest = h[-1]
            predictions[mandi] = [
                {
                    "date": (datetime.today() + timedelta(days=d)).strftime("%Y-%m-%d"),
                    "predicted_price": round(latest + avg_growth * d, 2),
                }
                for d in range(1, 31)
            ]
        return predictions

    def get_selling_advice(self, predictions: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
        best_price, best_day, best_mandi = 0.0, "", ""
        for mandi, days in predictions.items():
            top = max(days, key=lambda x: x["predicted_price"])
            if top["predicted_price"] > best_price:
                best_price, best_day, best_mandi = top["predicted_price"], top["date"], mandi
        return {
            "recommended_mandi": best_mandi,
            "recommended_date":  best_day,
            "expected_price":    round(best_price, 2),
            "message": f"Sell at {best_mandi} around {best_day} for the highest predicted price.",
        }

    def compare_mandis(self, crop: str, db: dict) -> List[Dict[str, Any]]:
        comparison = [{"mandi": m, "current_price": crops[crop][-1]} for m, crops in db.items()]
        comparison.sort(key=lambda x: x["current_price"], reverse=True)
        return comparison

    def list_districts(self) -> List[str]:
        return sorted(self.mandi_database.keys())

    def list_crops(self) -> List[str]:
        return self._all_crops()
