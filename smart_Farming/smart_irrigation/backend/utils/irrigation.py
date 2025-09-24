def calculate_water(soil_type, weather, crop_type, area=1, crop_stage="mid-season"):
    """
    Calculate optimal water requirements based on multiple factors
    Returns: dictionary with water recommendations
    """
    # Base water requirements (mm per day) for different crops
    base_water = {
        "wheat": {"initial": 2.5, "development": 4.5, "mid-season": 6.5, "late-season": 3.5},
        "rice": {"initial": 4.5, "development": 7.0, "mid-season": 9.5, "late-season": 6.0},
        "tomato": {"initial": 2.0, "development": 4.0, "mid-season": 6.5, "late-season": 4.5},
        "corn": {"initial": 2.5, "development": 5.0, "mid-season": 7.5, "late-season": 5.0},
        "cotton": {"initial": 2.0, "development": 5.5, "mid-season": 8.0, "late-season": 4.5}
    }
    
    # Soil type factors
    soil_factors = {
        "sandy": 1.3,    # Sandy soil needs more water
        "loamy": 1.0,    # Loamy soil is standard
        "clay": 0.8      # Clay soil retains more water
    }
    
    # Weather condition factors
    weather_factors = {
        "sunny": 1.5,    # Sunny days need more water
        "cloudy": 1.0,   # Cloudy days are standard
        "rainy": 0.5     # Rainy days need less water
    }
    
    # Crop growth stage factors
    stage_factors = {
        "initial": 0.6,
        "development": 0.8,
        "mid-season": 1.0,
        "late-season": 0.7
    }
    
    # Get base values with defaults
    crop_data = base_water.get(crop_type.lower(), base_water["wheat"])
    water_mm = crop_data.get(crop_stage, 4.0)
    
    # Apply factors
    soil_factor = soil_factors.get(soil_type.lower(), 1.0)
    weather_factor = weather_factors.get(weather.lower(), 1.0)
    stage_factor = stage_factors.get(crop_stage, 1.0)
    
    # Calculate final water need
    water_need = water_mm * soil_factor * weather_factor * stage_factor
    
    # Convert to practical units (mm to liters per acre)
    # 1 mm water depth = 10,000 liters per hectare = ~4,047 liters per acre
    liters_per_acre = water_need * 4047
    total_liters = liters_per_acre * float(area)
    
    # Generate recommendations
    recommendations = {
        "sunny": "Water early morning or late evening to reduce evaporation.",
        "cloudy": "Good day for irrigation. Moderate water application needed.",
        "rainy": "Reduce or skip irrigation. Natural rainfall should suffice."
    }
    
    return {
        "water_amount_mm": round(water_need, 2),
        "liters_per_acre": round(liters_per_acre, 2),
        "total_liters": round(total_liters, 2),
        "area_acres": float(area),
        "recommendation": recommendations.get(weather.lower(), "Irrigate as needed."),
        "best_time": "Early morning (5-8 AM) is optimal for irrigation.",
        "factors_applied": {
            "soil_factor": soil_factor,
            "weather_factor": weather_factor,
            "stage_factor": stage_factor
        }
    }