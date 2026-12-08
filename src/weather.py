import math

import requests

WEATHER_CONDITIONS = {
    "Clear": (0, 0, 5, 270),
    "Overcast": (100, 0, 15, 270),
    "Rain": (90, 1.5, 30, 270),
    "Heavy rain": (100, 3.0, 45, 90)
}

WEATHER_PRESETS = {
    "Clear day": (1, "Clear"),
    "Overcast day": (1, "Overcast"),
    "Rainy day": (1, "Rain"),
    "Rainy night": (0, "Rain"),
    "Clear night": (0, "Clear")
}

RAIN_LEVELS = {
    "Off": 0,
    "Low": 0.25,
    "Medium": 1.5,
    "High": 3.0
}

CLOUD_LEVELS = {
    "Low": 0,
    "Medium": 50,
    "High": 100
}


def get_manual_weather(is_day, condition):
    clouds, rain, wind, direction = WEATHER_CONDITIONS[condition]

    temperature = 25 if is_day == 1 else 12

    return {
        "temperature_2m": temperature,
        "is_day": is_day,
        "cloud_cover": clouds,
        "rain": rain,
        "showers": 0,
        "precipitation": rain,
        "interval": 900,
        "wind_speed_10m": wind,
        "wind_direction_10m": direction
    }


def get_custom_weather(is_day, rain_level, cloud_level):
    if rain_level == "Off":
        condition = "Clear"
    elif rain_level == "High":
        condition = "Heavy rain"
    else:
        condition = "Rain"

    weather = get_manual_weather(is_day, condition)

    rain = RAIN_LEVELS[rain_level]

    weather["rain"] = rain
    weather["precipitation"] = rain
    weather["cloud_cover"] = CLOUD_LEVELS[cloud_level]

    return weather


def get_demo_weather(preset):
    is_day, condition = WEATHER_PRESETS[preset]

    return get_manual_weather(is_day, condition)


def get_weather(latitude, longitude):
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,rain,showers,precipitation,"
        "wind_speed_10m,wind_direction_10m,cloud_cover,is_day",
        "timezone": "America/Chicago"
    }

    response = requests.get(url, params=params, timeout=3)
    response.raise_for_status()

    data = response.json()
    current = data["current"]

    return current


def try_get_weather(latitude, longitude):
    try:
        return get_weather(latitude, longitude)

    except (requests.RequestException, KeyError, ValueError) as error:
        print(f"Weather API error: {error}")
        return None


def get_rain_rate(weather):
    rainfall = weather["rain"] + weather["showers"]
    interval_hours = weather["interval"] / 3600

    return rainfall / interval_hours


def get_wind_velocity(weather):
    speed = weather["wind_speed_10m"]
    direction = weather["wind_direction_10m"]

    angle = math.radians(direction)

    wind_x = -math.sin(angle) * speed * 10

    return wind_x


if __name__ == "__main__":
    weather = get_weather(33.1972, -96.6398)

    print("Current Weather - McKinney, TX")
    print(f"Temperature: {weather['temperature_2m']} C")
    print(f"Rain: {weather['rain']} mm")
    print(f"Wind Speed: {weather['wind_speed_10m']} km/h")
    print(f"Cloud Cover: {weather['cloud_cover']}%")

    wind_x = get_wind_velocity(weather)

    print(f"Wind Direction: {weather['wind_direction_10m']} degrees")
    print(f"Horizontal Velocity: {wind_x:.2f} px/s")

    demo = get_demo_weather("Rainy day")

    print(demo)
    print(get_rain_rate(demo))
    print(get_wind_velocity(demo))

    print(get_manual_weather(1, "Heavy rain"))
    print(get_manual_weather(0, "Heavy rain"))