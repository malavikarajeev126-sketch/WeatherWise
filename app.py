"""
app.py - WeatherWise Flask application.

Routes:
    /                  Home page with the search form
    /weather           Search for a city (shows weather, or a list if several cities match)
    /weather/details   Show weather for one specific city the user picked
"""

from flask import Flask, render_template, request

from weather import (
    search_city,
    get_weather,
    WeatherError,
    InvalidInputError,
    CityNotFoundError,
)

app = Flask(__name__)


def render_page(status=200, **context):
    """
    Render index.html with safe defaults for every variable the template uses.
    This way the template never breaks because a variable is missing.
    """
    page_data = {
        "query": "",        # what the user typed in the search box
        "matches": None,    # list of cities when the search is ambiguous
        "weather": None,    # weather data from weather.py
        "location": None,   # the city the weather belongs to
        "error": None,      # friendly error message, if any
    }
    page_data.update(context)
    return render_template("index.html", **page_data), status


def error_status(error):
    """Pick an HTTP status code that matches the kind of error."""
    if isinstance(error, InvalidInputError):
        return 400   # bad request
    if isinstance(error, CityNotFoundError):
        return 404   # not found
    return 502       # the weather service (Open-Meteo) failed


# ---------------------------------------------------------------------------
# Home page
# ---------------------------------------------------------------------------
@app.route("/")
def home():
    return render_page()


# ---------------------------------------------------------------------------
# Search by city name
# ---------------------------------------------------------------------------
@app.route("/weather")
def weather_search():
    query = request.args.get("city", "").strip()

    try:
        matches = search_city(query, count=5)

        # Only one match: no need to ask the user, show the weather directly.
        if len(matches) == 1:
            location = matches[0]
            weather = get_weather(location["latitude"], location["longitude"])
            return render_page(query=query, weather=weather, location=location)

        # Several matches: let the user choose by country / state.
        return render_page(query=query, matches=matches)

    except WeatherError as error:
        return render_page(status=error_status(error), query=query, error=str(error))


# ---------------------------------------------------------------------------
# Weather for one specific city the user picked from the list
# ---------------------------------------------------------------------------
@app.route("/weather/details")
def weather_details():
    location = {
        "name": request.args.get("name", ""),
        "admin1": request.args.get("admin1", ""),
        "country": request.args.get("country", ""),
        "latitude": request.args.get("lat", ""),
        "longitude": request.args.get("lon", ""),
    }

    try:
        # get_weather() validates the coordinates for us.
        weather = get_weather(location["latitude"], location["longitude"])
        return render_page(query=location["name"], weather=weather, location=location)

    except WeatherError as error:
        return render_page(
            status=error_status(error), query=location["name"], error=str(error)
        )


if __name__ == "__main__":
    app.run(debug=True)