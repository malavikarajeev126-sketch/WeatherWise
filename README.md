# WeatherWise
A modern weather dashboard built with Python, Flask and Open-Meteo API.

# WeatherWise

WeatherWise is a simple weather dashboard built using Python and Flask. It allows users to search for a city and view its current weather conditions along with a five-day forecast.

I started this project to get more familiar with Flask, API integration and building a complete web application using Python.

The weather data is fetched from the Open-Meteo API, which does not require an API key.

## Features

- Search for cities around the world
- Current temperature and weather conditions
- Humidity and wind speed
- Five-day weather forecast
- Daily precipitation probability
- Location selection when multiple cities have the same name
- Responsive interface for desktop and mobile
- Error handling for invalid searches and API failures

## Technologies Used

- Python
- Flask
- HTML, CSS and JavaScript
- Open-Meteo API
- Pytest
- Git and GitHub

## Project Structure

```
WeatherWise/
├── app.py
├── weather.py
├── requirements.txt
├── README.md
├── .gitignore
├── templates/
│   └── index.html
├── static/
│   ├── style.css
│   └── script.js
└── tests/
    └── test_weather.py
```

`app.py` handles the Flask routes and connects the frontend to the backend.

`weather.py` handles city searches, API requests, weather data processing and error handling.

The templates and static folders contain the user interface.

## How to Run Locally

Clone the repository:

```bash
git clone https://github.com/malavikarajeev126-sketch/WeatherWise.git
cd WeatherWise
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment.

For Windows:

```bash
.venv\Scripts\activate
```

For Linux or macOS:

```bash
source .venv/bin/activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Start the Flask application:

```bash
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## How It Works

When a user searches for a city, the application sends a request to the Open-Meteo Geocoding API to obtain its coordinates.

If multiple locations are found, the user can select the correct city based on its state and country.

The coordinates are then passed to the Forecast API to retrieve the current weather and the forecast for the next five days.

Flask processes the results and displays them on the dashboard.

## Testing

The project includes 24 automated tests written using pytest.

The tests cover city searches, weather data processing, invalid inputs, network failures and Flask routes.

External API calls are mocked so the tests can run without an internet connection.

To run the tests:

```bash
python -m pytest -v
```

## What I Learned

Working on this project helped me understand how a Python backend communicates with a frontend and an external API.

I also learned more about:

- Flask routing and HTML templates
- Working with JSON responses
- Exception handling
- Input validation
- Automated testing
- Git commits and version control
- Cloud development using GitHub Codespaces

I used AI coding assistance during development and tested the application as I worked through each stage.

## Future Improvements

There are a few features I would like to add later:

- Hourly weather forecasts
- Search history
- Favourite cities
- Weather charts
- Dark mode

## API Reference

Weather data is provided by Open-Meteo.

https://open-meteo.com/
