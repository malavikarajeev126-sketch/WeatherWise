"""
weather.py - WeatherWise backend logic.

Talks to the Open-Meteo Geocoding and Forecast APIs (no API key needed).
This module has no Flask code, so it can be tested on its own.
"""

import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
REQUEST_TIMEOUT = 10  # seconds

# WMO weather interpretation codes used by Open-Meteo
WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


# ---------------------------------------------------------------------------
# Custom exceptions
# ---------------------------------------------------------------------------
class WeatherError(Exception):
    """Base class for all WeatherWise errors."""


class InvalidInputError(WeatherError):
    """The caller supplied bad input (empty city, invalid coordinates)."""


class CityNotFoundError(WeatherError):
    """The geocoding API found no match for the city."""


class APIError(WeatherError):
    """The Open-Meteo API failed, timed out, or returned unexpected data."""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def describe_weather(code):
    """Convert a WMO weather code into readable text."""
    return WEATHER_CODES.get(code, "Unknown")


def _get_json(url, params):
    """GET a URL and return parsed JSON, converting failures to APIError."""
    try:
        response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        raise APIError("The weather service took too long to respond.")
    except requests.exceptions.ConnectionError:
        raise APIError("Could not connect to the weather service.")
    except requests.exceptions.HTTPError as e:
        raise APIError(f"Weather service returned an error: {e.response.status_code}.")
    except ValueError:
        raise APIError("Weather service returned an invalid response.")
    except requests.exceptions.RequestException:
        raise APIError("Unexpected network error while contacting the weather service.")


# ---------------------------------------------------------------------------
# 1. City search (Geocoding API)
# ---------------------------------------------------------------------------
def search_city(name, count=5):
    """
    Search for cities by name.

    Returns a list of dicts:
        {"name", "country", "admin1", "latitude", "longitude"}
    Raises InvalidInputError, CityNotFoundError, or APIError.
    """
    if not isinstance(name, str) or not name.strip():
        raise InvalidInputError("Please enter a city name.")

    data = _get_json(
        GEOCODING_URL,
        {"name": name.strip(), "count": count, "language": "en", "format": "json"},
    )

    results = data.get("results")
    if not results:
        raise CityNotFoundError(f"No city found matching '{name.strip()}'.")

    try:
        return [
            {
                "name": r["name"],
                "country": r.get("country", ""),
                "admin1": r.get("admin1", ""),  # state / region
                "latitude": r["latitude"],
                "longitude": r["longitude"],
            }
            for r in results
        ]
    except KeyError:
        raise APIError("Geocoding service returned incomplete data.")


# ---------------------------------------------------------------------------
# 2-4. Weather fetching (Forecast API)
# ---------------------------------------------------------------------------
def get_weather(latitude, longitude):
    """
    Fetch current weather and a 5-day forecast for a coordinate pair.

    Returns:
        {
          "current": {temperature, humidity, wind_speed, condition, weather_code},
          "forecast": [ {date, temp_max, temp_min, precipitation_probability,
                         condition, weather_code} x5 ],
          "units": {temperature, wind_speed, humidity}
        }
    """
    try:
        latitude = float(latitude)
        longitude = float(longitude)
    except (TypeError, ValueError):
        raise InvalidInputError("Latitude and longitude must be numbers.")

    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        raise InvalidInputError("Coordinates are out of range.")

    data = _get_json(
        FORECAST_URL,
        {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,"
                     "precipitation_probability_max",
            "forecast_days": 5,
            "timezone": "auto",
        },
    )

    try:
        cur = data["current"]
        daily = data["daily"]

        current = {
            "temperature": cur["temperature_2m"],
            "humidity": cur["relative_humidity_2m"],
            "wind_speed": cur["wind_speed_10m"],
            "weather_code": cur["weather_code"],
            "condition": describe_weather(cur["weather_code"]),
        }

        forecast = []
        for i, date in enumerate(daily["time"]):
            forecast.append(
                {
                    "date": date,
                    "temp_max": daily["temperature_2m_max"][i],
                    "temp_min": daily["temperature_2m_min"][i],
                    "precipitation_probability": daily["precipitation_probability_max"][i],
                    "weather_code": daily["weather_code"][i],
                    "condition": describe_weather(daily["weather_code"][i]),
                }
            )

        units = {
            "temperature": data["current_units"]["temperature_2m"],
            "wind_speed": data["current_units"]["wind_speed_10m"],
            "humidity": data["current_units"]["relative_humidity_2m"],
        }
    except (KeyError, IndexError, TypeError):
        raise APIError("Weather service returned incomplete data.")

    return {"current": current, "forecast": forecast, "units": units}


# ---------------------------------------------------------------------------
# Convenience: city name -> full weather report
# ---------------------------------------------------------------------------
def get_weather_for_city(city_name):
    """Look up a city and return its weather, plus the matched location."""
    location = search_city(city_name, count=1)[0]
    weather = get_weather(location["latitude"], location["longitude"])
    weather["location"] = location
    return weather


# ---------------------------------------------------------------------------
# Quick manual test:  python weather.py Kochi
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import json
    import sys

    city = " ".join(sys.argv[1:]) or "Kochi"
    try:
        print(json.dumps(get_weather_for_city(city), indent=2))
    except WeatherError as err:
        print(f"Error: {err}")