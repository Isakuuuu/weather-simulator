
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

print(current)
