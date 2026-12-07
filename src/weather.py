import math

import requests


def get_weather(latitude, longitude):
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,rain,showers,precipitation,"
        "wind_speed_10m,wind_direction_10m,cloud_cover,is_day",
        "timezone": "America/Chicago"
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()

    data = response.json()
    current = data["current"]

    return current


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