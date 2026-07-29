"""
crop_recommendation_agent.py
Smart Agriculture Advisor - Crop Recommendation Agent
Tamil Nadu specific: 38 districts, 15 crops, seasonal calendar
"""

from __future__ import annotations
from typing import Any, Dict, List, Optional

# ── Crop database ──────────────────────────────────────────────────────
CROP_DB: Dict[str, Dict[str, Any]] = {
    "rice": {
        "ph_min": 5.5, "ph_max": 7.0, "temp_min": 20, "temp_max": 35,
        "rainfall_min": 600, "rainfall_max": 2000,
        "soil_types": ["clay", "loamy", "alluvial"],
        "water_need": "high", "duration": 120, "market_demand": "high",
        "rotation_after": ["pulses", "wheat", "maize", "groundnut"],
        "seasons": ["Kuruvai (Jun–Sep)", "Samba (Aug–Jan)", "Thaladi (Oct–Feb)"],
        "districts": ["Thanjavur", "Tiruvarur", "Nagapattinam", "Mayiladuthurai", "Tiruchirappalli", "Cuddalore"],
        "fertilizer": "NPK 120:60:60 kg/ha",
        "pests": ["Brown Plant Hopper", "Stem Borer", "Leaf Folder"],
    },
    "wheat": {
        "ph_min": 6.0, "ph_max": 7.5, "temp_min": 10, "temp_max": 25,
        "rainfall_min": 300, "rainfall_max": 900,
        "soil_types": ["loamy", "clay", "alluvial", "black soil"],
        "water_need": "medium", "duration": 110, "market_demand": "high",
        "rotation_after": ["rice", "pulses", "soybean"],
        "seasons": ["Rabi (Nov–Mar)"],
        "districts": ["Vellore", "Dharmapuri", "Salem", "Krishnagiri"],
        "fertilizer": "NPK 100:50:50 kg/ha",
        "pests": ["Aphids", "Rust", "Powdery Mildew"],
    },
    "maize": {
        "ph_min": 5.8, "ph_max": 7.0, "temp_min": 18, "temp_max": 32,
        "rainfall_min": 500, "rainfall_max": 1200,
        "soil_types": ["loamy", "sandy loam", "alluvial"],
        "water_need": "medium", "duration": 90, "market_demand": "medium",
        "rotation_after": ["pulses", "wheat", "soybean"],
        "seasons": ["Kharif (Jun–Oct)", "Rabi (Nov–Mar)"],
        "districts": ["Dharmapuri", "Krishnagiri", "Salem", "Namakkal", "Erode"],
        "fertilizer": "NPK 150:75:75 kg/ha",
        "pests": ["Fall Armyworm", "Stem Borer", "Aphids"],
    },
    "soybean": {
        "ph_min": 6.0, "ph_max": 7.5, "temp_min": 20, "temp_max": 30,
        "rainfall_min": 450, "rainfall_max": 1000,
        "soil_types": ["loamy", "black soil", "alluvial"],
        "water_need": "medium", "duration": 100, "market_demand": "high",
        "rotation_after": ["wheat", "maize", "rice"],
        "seasons": ["Kharif (Jun–Oct)"],
        "districts": ["Coimbatore", "Erode", "Salem", "Tiruppur"],
        "fertilizer": "NPK 30:60:30 kg/ha",
        "pests": ["Girdle Beetle", "Leaf Eating Caterpillar", "Whitefly"],
    },
    "pulses": {
        "ph_min": 6.0, "ph_max": 7.5, "temp_min": 15, "temp_max": 30,
        "rainfall_min": 300, "rainfall_max": 700,
        "soil_types": ["loamy", "sandy loam", "red soil", "black soil"],
        "water_need": "low", "duration": 80, "market_demand": "high",
        "rotation_after": ["rice", "wheat", "maize", "cotton"],
        "seasons": ["Rabi (Nov–Feb)", "Summer (Feb–May)"],
        "districts": ["Vellore", "Tiruvannamalai", "Villupuram", "Cuddalore", "Pudukkottai"],
        "fertilizer": "NPK 20:40:20 kg/ha",
        "pests": ["Pod Borer", "Aphids", "Thrips"],
    },
    "cotton": {
        "ph_min": 5.8, "ph_max": 7.0, "temp_min": 21, "temp_max": 35,
        "rainfall_min": 500, "rainfall_max": 1200,
        "soil_types": ["black soil", "loamy", "alluvial"],
        "water_need": "high", "duration": 160, "market_demand": "medium",
        "rotation_after": ["pulses", "wheat", "soybean"],
        "seasons": ["Kharif (Jun–Nov)"],
        "districts": ["Coimbatore", "Tiruppur", "Erode", "Virudhunagar", "Madurai"],
        "fertilizer": "NPK 100:50:50 kg/ha",
        "pests": ["Bollworm", "Whitefly", "Thrips", "Aphids"],
    },
    "sugarcane": {
        "ph_min": 6.0, "ph_max": 7.5, "temp_min": 20, "temp_max": 38,
        "rainfall_min": 750, "rainfall_max": 2500,
        "soil_types": ["loamy", "alluvial", "black soil"],
        "water_need": "high", "duration": 365, "market_demand": "medium",
        "rotation_after": ["pulses", "wheat", "groundnut"],
        "seasons": ["Plant crop (Jan–Mar)", "Ratoon crop (year-round)"],
        "districts": ["Thanjavur", "Tiruvarur", "Erode", "Coimbatore", "Tiruppur", "Vellore"],
        "fertilizer": "NPK 250:100:120 kg/ha",
        "pests": ["Early Shoot Borer", "Internode Borer", "Woolly Aphid"],
    },
    "groundnut": {
        "ph_min": 6.0, "ph_max": 7.0, "temp_min": 22, "temp_max": 35,
        "rainfall_min": 400, "rainfall_max": 1000,
        "soil_types": ["sandy loam", "red soil", "loamy"],
        "water_need": "medium", "duration": 100, "market_demand": "high",
        "rotation_after": ["rice", "maize", "pulses", "cotton"],
        "seasons": ["Kharif (Jun–Oct)", "Rabi (Nov–Mar)"],
        "districts": ["Tiruvannamalai", "Villupuram", "Vellore", "Ramanathapuram", "Virudhunagar"],
        "fertilizer": "NPK 25:50:75 kg/ha + Gypsum 400 kg/ha",
        "pests": ["Leaf Miner", "Tikka Disease", "Stem Rot"],
    },
    "turmeric": {
        "ph_min": 5.5, "ph_max": 7.0, "temp_min": 20, "temp_max": 35,
        "rainfall_min": 1000, "rainfall_max": 2000,
        "soil_types": ["loamy", "clay loam", "alluvial"],
        "water_need": "high", "duration": 270, "market_demand": "high",
        "rotation_after": ["rice", "pulses", "maize"],
        "seasons": ["Kharif (May–Jun planting, harvest Dec–Jan)"],
        "districts": ["Erode", "Salem", "Namakkal", "Coimbatore", "Dharmapuri"],
        "fertilizer": "NPK 60:50:120 kg/ha + FYM 25 t/ha",
        "pests": ["Rhizome Rot", "Leaf Blotch", "Shoot Borer"],
    },
    "banana": {
        "ph_min": 6.0, "ph_max": 7.5, "temp_min": 20, "temp_max": 35,
        "rainfall_min": 900, "rainfall_max": 2200,
        "soil_types": ["loamy", "alluvial", "clay loam"],
        "water_need": "high", "duration": 300, "market_demand": "high",
        "rotation_after": ["pulses", "groundnut"],
        "seasons": ["Year-round (peak planting Jun–Jul)"],
        "districts": ["Theni", "Dindigul", "Madurai", "Tirunelveli", "Kanyakumari", "Tenkasi"],
        "fertilizer": "NPK 200:60:300 kg/ha",
        "pests": ["Banana Weevil", "Sigatoka Leaf Spot", "Panama Wilt"],
    },
    "tomato": {
        "ph_min": 6.0, "ph_max": 7.0, "temp_min": 18, "temp_max": 30,
        "rainfall_min": 400, "rainfall_max": 1200,
        "soil_types": ["loamy", "sandy loam", "red soil"],
        "water_need": "medium", "duration": 75, "market_demand": "high",
        "rotation_after": ["pulses", "maize", "groundnut"],
        "seasons": ["Kharif (Jun–Sep)", "Rabi (Oct–Jan)"],
        "districts": ["Dharmapuri", "Krishnagiri", "Vellore", "Tiruvannamalai", "Dindigul"],
        "fertilizer": "NPK 120:80:80 kg/ha",
        "pests": ["Fruit Borer", "Leaf Curl Virus", "Early Blight"],
    },
    "onion": {
        "ph_min": 6.0, "ph_max": 7.5, "temp_min": 13, "temp_max": 28,
        "rainfall_min": 350, "rainfall_max": 750,
        "soil_types": ["loamy", "sandy loam", "red soil"],
        "water_need": "medium", "duration": 90, "market_demand": "high",
        "rotation_after": ["pulses", "wheat", "maize"],
        "seasons": ["Kharif (Jun–Sep)", "Rabi (Nov–Feb)"],
        "districts": ["Perambalur", "Ariyalur", "Pudukkottai", "Sivaganga", "Ramanathapuram"],
        "fertilizer": "NPK 100:50:100 kg/ha",
        "pests": ["Thrips", "Purple Blotch", "Basal Rot"],
    },
    "chilli": {
        "ph_min": 6.0, "ph_max": 7.0, "temp_min": 20, "temp_max": 32,
        "rainfall_min": 600, "rainfall_max": 1200,
        "soil_types": ["loamy", "sandy loam", "black soil"],
        "water_need": "medium", "duration": 120, "market_demand": "high",
        "rotation_after": ["pulses", "groundnut", "maize"],
        "seasons": ["Kharif (Jun–Oct)", "Rabi (Nov–Mar)"],
        "districts": ["Ramanathapuram", "Virudhunagar", "Thoothukudi", "Tirunelveli", "Madurai"],
        "fertilizer": "NPK 100:50:50 kg/ha",
        "pests": ["Thrips", "Mites", "Fruit Borer", "Anthracnose"],
    },
    "coconut": {
        "ph_min": 5.5, "ph_max": 8.0, "temp_min": 20, "temp_max": 35,
        "rainfall_min": 1000, "rainfall_max": 3000,
        "soil_types": ["sandy loam", "loamy", "alluvial", "red soil"],
        "water_need": "high", "duration": 1825, "market_demand": "high",
        "rotation_after": ["banana", "pulses"],
        "seasons": ["Year-round (perennial)"],
        "districts": ["Coimbatore", "Tiruppur", "Erode", "Kanyakumari", "Tenkasi", "Tirunelveli"],
        "fertilizer": "NPK 500:320:1200 g/palm/year",
        "pests": ["Rhinoceros Beetle", "Red Palm Weevil", "Eriophyid Mite"],
    },
    "tapioca": {
        "ph_min": 5.5, "ph_max": 7.5, "temp_min": 20, "temp_max": 35,
        "rainfall_min": 750, "rainfall_max": 1500,
        "soil_types": ["sandy loam", "red soil", "loamy"],
        "water_need": "low", "duration": 270, "market_demand": "medium",
        "rotation_after": ["pulses", "groundnut"],
        "seasons": ["Year-round (peak Jun–Jul planting)"],
        "districts": ["Salem", "Namakkal", "Erode", "Dharmapuri", "Krishnagiri"],
        "fertilizer": "NPK 100:100:100 kg/ha",
        "pests": ["Cassava Mealybug", "Whitefly", "Red Spider Mite"],
    },
}

# ── District soil profiles ─────────────────────────────────────────────
DISTRICT_SOIL: Dict[str, Dict[str, Any]] = {
    "Chennai":         {"soil": "alluvial",   "ph": 7.0, "rainfall": 1400, "temp": 32},
    "Kancheepuram":    {"soil": "alluvial",   "ph": 6.8, "rainfall": 1200, "temp": 31},
    "Chengalpattu":    {"soil": "alluvial",   "ph": 6.9, "rainfall": 1250, "temp": 31},
    "Tiruvallur":      {"soil": "alluvial",   "ph": 6.7, "rainfall": 1100, "temp": 31},
    "Vellore":         {"soil": "red soil",   "ph": 6.5, "rainfall": 950,  "temp": 30},
    "Ranipet":         {"soil": "red soil",   "ph": 6.4, "rainfall": 920,  "temp": 30},
    "Tirupattur":      {"soil": "red soil",   "ph": 6.3, "rainfall": 900,  "temp": 29},
    "Tiruvannamalai":  {"soil": "red soil",   "ph": 6.5, "rainfall": 980,  "temp": 31},
    "Villupuram":      {"soil": "sandy loam", "ph": 6.6, "rainfall": 1050, "temp": 31},
    "Cuddalore":       {"soil": "alluvial",   "ph": 6.8, "rainfall": 1300, "temp": 31},
    "Kallakurichi":    {"soil": "red soil",   "ph": 6.5, "rainfall": 1000, "temp": 30},
    "Salem":           {"soil": "red soil",   "ph": 6.2, "rainfall": 880,  "temp": 30},
    "Namakkal":        {"soil": "red soil",   "ph": 6.3, "rainfall": 900,  "temp": 30},
    "Dharmapuri":      {"soil": "red soil",   "ph": 6.0, "rainfall": 820,  "temp": 29},
    "Krishnagiri":     {"soil": "red soil",   "ph": 6.1, "rainfall": 850,  "temp": 29},
    "Erode":           {"soil": "loamy",      "ph": 6.5, "rainfall": 700,  "temp": 31},
    "Tiruppur":        {"soil": "loamy",      "ph": 6.4, "rainfall": 680,  "temp": 30},
    "Coimbatore":      {"soil": "loamy",      "ph": 6.5, "rainfall": 650,  "temp": 29},
    "Nilgiris":        {"soil": "loamy",      "ph": 5.8, "rainfall": 2200, "temp": 18},
    "Karur":           {"soil": "loamy",      "ph": 6.5, "rainfall": 780,  "temp": 31},
    "Tiruchirappalli": {"soil": "black soil", "ph": 7.0, "rainfall": 840,  "temp": 31},
    "Perambalur":      {"soil": "black soil", "ph": 7.0, "rainfall": 820,  "temp": 31},
    "Ariyalur":        {"soil": "black soil", "ph": 7.1, "rainfall": 830,  "temp": 31},
    "Thanjavur":       {"soil": "clay",       "ph": 6.8, "rainfall": 1100, "temp": 31},
    "Tiruvarur":       {"soil": "clay",       "ph": 6.7, "rainfall": 1150, "temp": 30},
    "Nagapattinam":    {"soil": "alluvial",   "ph": 6.8, "rainfall": 1400, "temp": 31},
    "Mayiladuthurai":  {"soil": "clay",       "ph": 6.8, "rainfall": 1200, "temp": 31},
    "Pudukkottai":     {"soil": "black soil", "ph": 7.0, "rainfall": 860,  "temp": 31},
    "Sivaganga":       {"soil": "black soil", "ph": 7.0, "rainfall": 880,  "temp": 31},
    "Ramanathapuram":  {"soil": "sandy loam", "ph": 7.2, "rainfall": 780,  "temp": 32},
    "Madurai":         {"soil": "black soil", "ph": 7.0, "rainfall": 850,  "temp": 32},
    "Dindigul":        {"soil": "loamy",      "ph": 6.5, "rainfall": 820,  "temp": 30},
    "Theni":           {"soil": "loamy",      "ph": 6.4, "rainfall": 900,  "temp": 30},
    "Virudhunagar":    {"soil": "black soil", "ph": 6.8, "rainfall": 780,  "temp": 31},
    "Tirunelveli":     {"soil": "black soil", "ph": 6.8, "rainfall": 680,  "temp": 31},
    "Tenkasi":         {"soil": "loamy",      "ph": 6.5, "rainfall": 1100, "temp": 30},
    "Thoothukudi":     {"soil": "sandy loam", "ph": 7.2, "rainfall": 650,  "temp": 32},
    "Kanyakumari":     {"soil": "loamy",      "ph": 6.2, "rainfall": 1700, "temp": 29},
}


def recommend_crops(
    ph: float,
    temperature: float,
    rainfall: float,
    soil_type: str,
    water_availability: str,
    previous_crop: Optional[str] = None,
    district: Optional[str] = None,
) -> List[Dict[str, Any]]:
    scored = []
    soil_type         = soil_type.lower().strip()
    water_availability = water_availability.lower().strip()

    for crop, info in CROP_DB.items():
        score = 0

        if info["ph_min"] <= ph <= info["ph_max"]:
            score += 25
        elif abs(ph - info["ph_min"]) <= 0.5 or abs(ph - info["ph_max"]) <= 0.5:
            score += 10

        if info["temp_min"] <= temperature <= info["temp_max"]:
            score += 25
        elif abs(temperature - info["temp_min"]) <= 3 or abs(temperature - info["temp_max"]) <= 3:
            score += 10

        if info["rainfall_min"] <= rainfall <= info["rainfall_max"]:
            score += 20
        elif abs(rainfall - info["rainfall_min"]) <= 100 or abs(rainfall - info["rainfall_max"]) <= 100:
            score += 8

        if soil_type in info["soil_types"]:
            score += 15

        water_map = {"low": 1, "medium": 2, "high": 3}
        avail = water_map.get(water_availability, 2)
        need  = water_map.get(info["water_need"], 2)
        if avail >= need:   score += 15
        elif avail == need - 1: score += 5

        if previous_crop and crop in CROP_DB.get(previous_crop, {}).get("rotation_after", []):
            score += 10

        if district and district.title() in info.get("districts", []):
            score += 10

        if score > 0:
            scored.append({
                "crop":          crop,
                "score":         min(score, 100),
                "duration":      info["duration"],
                "water_need":    info["water_need"],
                "market_demand": info["market_demand"],
                "seasons":       info.get("seasons", []),
                "fertilizer":    info.get("fertilizer", ""),
            })

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:5]


def recommend_by_district(district: str) -> List[Dict[str, Any]]:
    """Auto-recommend crops using district soil profile."""
    profile = DISTRICT_SOIL.get(district.title())
    if not profile:
        return []
    return recommend_crops(
        ph=profile["ph"],
        temperature=profile["temp"],
        rainfall=profile["rainfall"],
        soil_type=profile["soil"],
        water_availability="medium",
        district=district,
    )


def suggest_rotation(previous_crop: str) -> List[str]:
    previous_crop = previous_crop.lower().strip()
    return CROP_DB.get(previous_crop, {}).get("rotation_after", list(CROP_DB.keys())[:4])


def get_crop_details(crop: str) -> Optional[Dict[str, Any]]:
    crop = crop.lower().strip()
    info = CROP_DB.get(crop)
    if not info:
        return None
    return {
        "ph_range":      f"{info['ph_min']} – {info['ph_max']}",
        "temperature":   f"{info['temp_min']}°C – {info['temp_max']}°C",
        "rainfall":      f"{info['rainfall_min']} – {info['rainfall_max']} mm",
        "soil_types":    ", ".join(info["soil_types"]),
        "water_need":    info["water_need"],
        "duration_days": info["duration"],
        "market_demand": info["market_demand"],
        "seasons":       ", ".join(info.get("seasons", [])),
        "key_districts": ", ".join(info.get("districts", [])),
        "fertilizer":    info.get("fertilizer", ""),
        "common_pests":  ", ".join(info.get("pests", [])),
    }


def get_district_profile(district: str) -> Optional[Dict[str, Any]]:
    profile = DISTRICT_SOIL.get(district.title())
    if not profile:
        return None
    return {
        "district":  district.title(),
        "soil_type": profile["soil"],
        "ph":        profile["ph"],
        "annual_rainfall_mm": profile["rainfall"],
        "avg_temperature_c":  profile["temp"],
    }


def list_districts() -> List[str]:
    return sorted(DISTRICT_SOIL.keys())
