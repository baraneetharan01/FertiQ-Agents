"""
yield_prediction_agent.py
Smart Agriculture Advisor - Yield Prediction Agent
Covers all 38 Tamil Nadu districts with district-specific soil & weather factors.
"""

from __future__ import annotations
from datetime import datetime
from typing import Any, Dict, List, Optional

# ── District-level soil & weather factors ─────────────────────────────
DISTRICT_FACTORS: Dict[str, Dict[str, float]] = {
    "Chennai":         {"soil": 0.88, "weather": 0.90},
    "Kancheepuram":    {"soil": 0.90, "weather": 0.91},
    "Chengalpattu":    {"soil": 0.89, "weather": 0.91},
    "Tiruvallur":      {"soil": 0.88, "weather": 0.90},
    "Vellore":         {"soil": 0.85, "weather": 0.87},
    "Ranipet":         {"soil": 0.84, "weather": 0.86},
    "Tirupattur":      {"soil": 0.83, "weather": 0.85},
    "Tiruvannamalai":  {"soil": 0.85, "weather": 0.87},
    "Villupuram":      {"soil": 0.86, "weather": 0.88},
    "Cuddalore":       {"soil": 0.90, "weather": 0.92},
    "Kallakurichi":    {"soil": 0.86, "weather": 0.88},
    "Salem":           {"soil": 0.84, "weather": 0.86},
    "Namakkal":        {"soil": 0.85, "weather": 0.87},
    "Dharmapuri":      {"soil": 0.82, "weather": 0.84},
    "Krishnagiri":     {"soil": 0.83, "weather": 0.85},
    "Erode":           {"soil": 0.88, "weather": 0.89},
    "Tiruppur":        {"soil": 0.87, "weather": 0.88},
    "Coimbatore":      {"soil": 0.90, "weather": 0.91},
    "Nilgiris":        {"soil": 0.92, "weather": 0.88},
    "Karur":           {"soil": 0.87, "weather": 0.88},
    "Tiruchirappalli": {"soil": 0.89, "weather": 0.90},
    "Perambalur":      {"soil": 0.87, "weather": 0.88},
    "Ariyalur":        {"soil": 0.87, "weather": 0.88},
    "Thanjavur":       {"soil": 0.96, "weather": 0.97},
    "Tiruvarur":       {"soil": 0.95, "weather": 0.96},
    "Nagapattinam":    {"soil": 0.94, "weather": 0.95},
    "Mayiladuthurai":  {"soil": 0.95, "weather": 0.96},
    "Pudukkottai":     {"soil": 0.88, "weather": 0.89},
    "Sivaganga":       {"soil": 0.88, "weather": 0.89},
    "Ramanathapuram":  {"soil": 0.82, "weather": 0.83},
    "Madurai":         {"soil": 0.90, "weather": 0.91},
    "Dindigul":        {"soil": 0.88, "weather": 0.89},
    "Theni":           {"soil": 0.89, "weather": 0.90},
    "Virudhunagar":    {"soil": 0.87, "weather": 0.88},
    "Tirunelveli":     {"soil": 0.87, "weather": 0.88},
    "Tenkasi":         {"soil": 0.90, "weather": 0.91},
    "Thoothukudi":     {"soil": 0.83, "weather": 0.84},
    "Kanyakumari":     {"soil": 0.91, "weather": 0.92},
}

# ── Typical NDVI series per crop ───────────────────────────────────────
CROP_NDVI_DEFAULTS: Dict[str, Dict[str, Any]] = {
    "rice":      {"ndvi": [0.22, 0.35, 0.50, 0.63, 0.72, 0.80, 0.79], "days": 90},
    "wheat":     {"ndvi": [0.20, 0.32, 0.48, 0.60, 0.70, 0.75, 0.72], "days": 80},
    "maize":     {"ndvi": [0.25, 0.38, 0.55, 0.68, 0.76, 0.82, 0.80], "days": 70},
    "soybean":   {"ndvi": [0.20, 0.30, 0.45, 0.58, 0.66, 0.72, 0.70], "days": 75},
    "pulses":    {"ndvi": [0.18, 0.28, 0.42, 0.54, 0.62, 0.68, 0.65], "days": 60},
    "cotton":    {"ndvi": [0.22, 0.34, 0.50, 0.64, 0.74, 0.80, 0.78], "days": 100},
    "sugarcane": {"ndvi": [0.30, 0.45, 0.62, 0.75, 0.84, 0.88, 0.87], "days": 180},
    "groundnut": {"ndvi": [0.20, 0.32, 0.48, 0.60, 0.68, 0.72, 0.70], "days": 75},
    "turmeric":  {"ndvi": [0.25, 0.38, 0.55, 0.68, 0.76, 0.80, 0.78], "days": 180},
    "banana":    {"ndvi": [0.35, 0.50, 0.65, 0.75, 0.82, 0.86, 0.85], "days": 200},
    "tomato":    {"ndvi": [0.22, 0.35, 0.52, 0.64, 0.70, 0.72, 0.68], "days": 60},
    "coconut":   {"ndvi": [0.40, 0.55, 0.68, 0.76, 0.82, 0.85, 0.84], "days": 365},
}


class YieldPredictionAgent:

    def __init__(self) -> None:
        self.crop_database = self._load_crop_coefficients()

    # ── Public API ─────────────────────────────────────────────────────

    def analyze(
        self,
        crop_type: str,
        ndvi_series: List[float],
        soil_factor: float,
        weather_factor: float,
        days_after_planting: int,
        district: Optional[str] = None,
    ) -> Dict[str, Any]:
        crop_type = crop_type.lower()
        if crop_type not in self.crop_database:
            raise ValueError(f"Unsupported crop: {crop_type}. Supported: {', '.join(self.crop_database)}")

        # Override factors with district defaults if provided
        if district:
            df = DISTRICT_FACTORS.get(district.title(), {})
            soil_factor    = df.get("soil", soil_factor)
            weather_factor = df.get("weather", weather_factor)

        coeff           = self.crop_database[crop_type]
        current_ndvi    = ndvi_series[-1]
        biomass         = self.calculate_biomass(crop_type, current_ndvi)
        adjusted_biomass = biomass * coeff["water_factor"]
        carbon          = self.calculate_carbon(adjusted_biomass)
        predicted_yield = self.predict_yield(adjusted_biomass, coeff["harvest_index"], soil_factor, weather_factor)
        growth_stage    = self.determine_growth_stage(current_ndvi, days_after_planting)
        ndvi_trend      = self.calculate_ndvi_trend(ndvi_series)
        harvest         = self.harvest_recommendation(growth_stage, ndvi_trend, days_after_planting)

        return {
            "generated_at":  datetime.now().isoformat(),
            "crop_type":     crop_type,
            "district":      district,
            "growth_stage":  growth_stage,
            "ndvi_trend":    ndvi_trend,
            "current_ndvi":  current_ndvi,
            "soil_factor":   soil_factor,
            "weather_factor": weather_factor,
            "prediction": {
                "biomass":          round(biomass, 2),
                "adjusted_biomass": round(adjusted_biomass, 2),
                "yield":            round(predicted_yield, 2),
                "carbon":           round(carbon, 2),
            },
            "harvest": harvest,
            "carbon_sequestration": {
                "estimated_carbon": round(carbon, 2),
                "unit": "tons/hectare",
            },
        }

    def analyze_by_district(self, crop_type: str, district: str) -> Dict[str, Any]:
        """Quick analysis using district defaults — no manual inputs needed."""
        defaults = CROP_NDVI_DEFAULTS.get(crop_type.lower(), CROP_NDVI_DEFAULTS["rice"])
        return self.analyze(
            crop_type=crop_type,
            ndvi_series=defaults["ndvi"],
            soil_factor=0.90,
            weather_factor=0.90,
            days_after_planting=defaults["days"],
            district=district,
        )

    # ── Crop coefficients ──────────────────────────────────────────────

    @staticmethod
    def _load_crop_coefficients() -> Dict[str, Dict[str, float]]:
        return {
            "rice":      {"a": 15.5, "b": 2.1, "harvest_index": 0.48, "water_factor": 1.00},
            "wheat":     {"a": 14.2, "b": 1.8, "harvest_index": 0.45, "water_factor": 0.96},
            "maize":     {"a": 17.0, "b": 2.5, "harvest_index": 0.50, "water_factor": 1.05},
            "soybean":   {"a": 13.8, "b": 1.6, "harvest_index": 0.42, "water_factor": 0.95},
            "pulses":    {"a": 12.5, "b": 1.3, "harvest_index": 0.40, "water_factor": 0.92},
            "cotton":    {"a": 16.3, "b": 2.2, "harvest_index": 0.38, "water_factor": 1.08},
            "sugarcane": {"a": 22.0, "b": 4.5, "harvest_index": 0.70, "water_factor": 1.10},
            "groundnut": {"a": 13.0, "b": 1.5, "harvest_index": 0.40, "water_factor": 0.93},
            "turmeric":  {"a": 14.5, "b": 2.0, "harvest_index": 0.55, "water_factor": 1.02},
            "banana":    {"a": 18.0, "b": 3.0, "harvest_index": 0.65, "water_factor": 1.08},
            "tomato":    {"a": 16.0, "b": 2.2, "harvest_index": 0.60, "water_factor": 1.05},
            "coconut":   {"a": 12.0, "b": 2.5, "harvest_index": 0.45, "water_factor": 1.00},
        }

    def calculate_biomass(self, crop_type: str, ndvi: float) -> float:
        c = self.crop_database[crop_type]
        return c["a"] * ndvi + c["b"]

    @staticmethod
    def calculate_carbon(biomass: float) -> float:
        return biomass * 0.45

    @staticmethod
    def predict_yield(biomass, harvest_index, soil_factor, weather_factor) -> float:
        return biomass * harvest_index * soil_factor * weather_factor

    @staticmethod
    def determine_growth_stage(ndvi: float, days: int) -> str:
        if days < 20 or ndvi < 0.30:  return "Seedling"
        if days < 45 or ndvi < 0.50:  return "Vegetative"
        if days < 80 or ndvi < 0.70:  return "Flowering"
        if ndvi < 0.85:                return "Grain Filling"
        return "Maturity"

    @staticmethod
    def calculate_ndvi_trend(ndvi_series: List[float]) -> str:
        if len(ndvi_series) < 2: return "Stable"
        change = ndvi_series[-1] - ndvi_series[0]
        if change > 0.08:  return "Increasing"
        if change < -0.08: return "Decreasing"
        return "Stable"

    @staticmethod
    def harvest_recommendation(growth_stage: str, trend: str, days: int) -> Dict[str, Any]:
        if growth_stage == "Maturity":
            return {"status": "Ready for Harvest", "days_to_harvest": 0}
        if trend == "Decreasing":
            return {"status": "Prepare for Harvest", "days_to_harvest": 7}
        if growth_stage == "Grain Filling":
            return {"status": "Harvest Soon", "days_to_harvest": 15}
        return {"status": "Growing", "days_to_harvest": max(90 - days, 15)}

    def list_districts(self) -> List[str]:
        return sorted(DISTRICT_FACTORS.keys())

    def list_crops(self) -> List[str]:
        return list(self.crop_database.keys())
