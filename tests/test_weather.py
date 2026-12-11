
import pytest
import requests
from unittest.mock import patch

from weather import (
    describe_weather,
    search_city,
    get_weather,
    get_weather_for_city,
    InvalidInputError,
    CityNotFoundError,
    APIError,
)

from app import app


# Sample city data
SAMPLE_CITY = {
    "name": "Kanhangad",
    "country": "India",
    "admin1": "Kerala",
    "latitude": 12.31,
    "longitude": 75.09,
}


# Sample API response
SAMPLE_WEATHER = {
    "current": {
        "temperature_2m": 28,
        "relative_humidity_2m": 75,
        "wind_speed_10m": 12,
        "weather_code": 2,
    },
    "daily": {
        "time": [
            "2026-12-11",
            "2026-12-12",
            "2026-12-13",
            "2026-12-14",
            "2026-12-15",
        ],
        "temperature_2m_max": [30, 31, 29, 30, 32],
        "temperature_2m_min": [23, 24, 23, 22, 24],
        "precipitation_probability_max": [10, 20, 40, 15, 5],
        "weather_code": [0, 2, 61, 1, 0],
    },
    "current_units": {
        "temperature_2m": "°C",
        "wind_speed_10m": "km/h",
        "relative_humidity_2m": "%",
    },
}


# ------------------------------------
# Weather description tests
# ------------------------------------

def test_clear_sky():
    assert describe_weather(0) == "Clear sky"


def test_partly_cloudy():
    assert describe_weather(2) == "Partly cloudy"


def test_rain():
    assert describe_weather(61) == "Slight rain"


def test_unknown_weather_code():
    assert describe_weather(999) == "Unknown"


# ------------------------------------
# City search tests
# ------------------------------------

def test_valid_city():
    with patch("weather._get_json",
               return_value={"results": [SAMPLE_CITY]}):

        results = search_city("Kanhangad")

        assert len(results) == 1
        assert results[0]["name"] == "Kanhangad"
        assert results[0]["country"] == "India"


def test_empty_city():
    with pytest.raises(InvalidInputError):
        search_city("")


def test_whitespace_city():
    with pytest.raises(InvalidInputError):
        search_city("   ")


def test_invalid_city():
    with patch("weather._get_json",
               return_value={"results": []}):

        with pytest.raises(CityNotFoundError):
            search_city("xyzabc123")


def test_multiple_cities():
    cities = [
        {
            "name": "Kochi",
            "country": "India",
            "admin1": "Kerala",
            "latitude": 9.93,
            "longitude": 76.26,
        },
        {
            "name": "Kochi",
            "country": "Japan",
            "admin1": "Kochi",
            "latitude": 33.55,
            "longitude": 133.53,
        },
    ]

    with patch("weather._get_json",
               return_value={"results": cities}):

        results = search_city("Kochi")

        assert len(results) == 2
        assert results[0]["country"] == "India"
        assert results[1]["country"] == "Japan"


# ------------------------------------
# Weather and forecast tests
# ------------------------------------

def test_current_weather():
    with patch("weather._get_json",
               return_value=SAMPLE_WEATHER):

        result = get_weather(12.31, 75.09)

        assert result["current"]["temperature"] == 28
        assert result["current"]["humidity"] == 75
        assert result["current"]["wind_speed"] == 12
        assert result["current"]["condition"] == "Partly cloudy"


def test_five_day_forecast():
    with patch("weather._get_json",
               return_value=SAMPLE_WEATHER):

        result = get_weather(12.31, 75.09)

        assert len(result["forecast"]) == 5
        assert result["forecast"][0]["temp_max"] == 30


def test_weather_units():
    with patch("weather._get_json",
               return_value=SAMPLE_WEATHER):

        result = get_weather(12.31, 75.09)

        assert result["units"]["temperature"] == "°C"
        assert result["units"]["wind_speed"] == "km/h"


def test_invalid_coordinates():
    with pytest.raises(InvalidInputError):
        get_weather("abc", "xyz")


def test_coordinates_out_of_range():
    with pytest.raises(InvalidInputError):
        get_weather(100, 200)


def test_incomplete_weather_data():
    with patch("weather._get_json", return_value={}):

        with pytest.raises(APIError):
            get_weather(12.31, 75.09)


def test_weather_for_city():
    with patch("weather.search_city",
               return_value=[SAMPLE_CITY]):

        with patch("weather._get_json",
                   return_value=SAMPLE_WEATHER):

            result = get_weather_for_city("Kanhangad")

            assert result["location"]["name"] == "Kanhangad"
            assert result["current"]["temperature"] == 28


# ------------------------------------
# Network failure tests
# ------------------------------------

def test_api_connection_error():
    with patch("weather.requests.get",
               side_effect=requests.exceptions.ConnectionError):

        with pytest.raises(APIError):
            search_city("Kanhangad")


def test_api_timeout():
    with patch("weather.requests.get",
               side_effect=requests.exceptions.Timeout):

        with pytest.raises(APIError):
            search_city("Kanhangad")


# ------------------------------------
# Flask application tests
# ------------------------------------

@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_home_route(client):
    response = client.get("/")

    assert response.status_code == 200


def test_empty_search_route(client):
    response = client.get("/weather?city=")

    assert response.status_code == 400


def test_city_not_found_route(client):
    with patch("app.search_city",
               side_effect=CityNotFoundError("City not found")):

        response = client.get("/weather?city=xyzabc123")

        assert response.status_code == 404


def test_api_failure_route(client):
    with patch("app.search_city",
               side_effect=APIError("Service unavailable")):

        response = client.get("/weather?city=Kochi")

        assert response.status_code == 502


def test_invalid_details_route(client):
    response = client.get("/weather/details?lat=abc&lon=xyz")

    assert response.status_code == 400


def test_successful_weather_route(client):
    with patch("app.search_city",
               return_value=[SAMPLE_CITY]):

        with patch("weather._get_json",
                   return_value=SAMPLE_WEATHER):

            response = client.get("/weather?city=Kanhangad")

            assert response.status_code == 200
            assert b"Kanhangad" in response.data
