
import requests

url = "https://api.open-meteo.com/v1/forecast"

params = {
    "latitude": 33.1972,
    "longitude": -96.6398,
    "current": "temperature_2m,rain,showers,precipitation,wind_speed_10m,wind_direction_10m,cloud_cover,is_day",
    "timezone": "America/Chicago"
}

response = requests.get(url, params=params, timeout=10)

data = response.json()
current = data["current"]

temperature = current["temperature_2m"]
rain = current["rain"]
showers = current["showers"]
precipitation = current["precipitation"]
wind_speed = current["wind_speed_10m"]
wind_direction = current["wind_direction_10m"]
cloud_cover = current["cloud_cover"]
is_day = current["is_day"]

print("Current Weather - McKinney, TX")
print(f"Temperature: {temperature} C")
print(f"Rain: {rain} mm")
print(f"Showers: {showers} mm")
print(f"Precipitation: {precipitation} mm")
print(f"Wind Speed: {wind_speed} km/h")
print(f"Wind Direction: {wind_direction} degrees")
print(f"Cloud Cover: {cloud_cover}%")
print(f"Daytime: {bool(is_day)}")
