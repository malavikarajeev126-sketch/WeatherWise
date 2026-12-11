"use strict";

/* ==========================================================
   WeatherWise front-end script. It does four small jobs:
   1. Turns weather codes into emoji icons
   2. Changes the background theme to match the current weather
   3. Formats forecast dates ("Saturday", "Dec 12")
   4. Shows a loading animation while the next page loads
   ========================================================== */

// Open-Meteo sends numeric weather codes (WMO codes).
// Each group below maps a set of codes to an icon and a background theme.
const WEATHER_GROUPS = [
  { codes: [0],                                       icon: "☀️", theme: "clear"  },
  { codes: [1],                                       icon: "🌤️", theme: "clear"  },
  { codes: [2],                                       icon: "⛅", theme: "cloudy" },
  { codes: [3],                                       icon: "☁️", theme: "cloudy" },
  { codes: [45, 48],                                  icon: "🌫️", theme: "fog"    },
  { codes: [51, 53, 55, 56, 57],                      icon: "🌦️", theme: "rain"   },
  { codes: [61, 63, 65, 66, 67, 80, 81, 82],          icon: "🌧️", theme: "rain"   },
  { codes: [71, 73, 75, 77, 85, 86],                  icon: "❄️", theme: "snow"   },
  { codes: [95, 96, 99],                              icon: "⛈️", theme: "storm"  },
];

const DEFAULT_WEATHER = { icon: "🌡️", theme: "default" };

// Find the icon/theme for a weather code (falls back to a default).
function getWeatherInfo(code) {
  const group = WEATHER_GROUPS.find((g) => g.codes.includes(Number(code)));
  return group || DEFAULT_WEATHER;
}

// 1. Fill every element that has data-weather-code with its icon.
function setIcons() {
  document.querySelectorAll("[data-weather-code]").forEach((el) => {
    el.textContent = getWeatherInfo(el.dataset.weatherCode).icon;
  });
}

// 2. Use the CURRENT weather's code to pick the page theme.
function setTheme() {
  const currentIcon = document.getElementById("current-icon");
  const theme = currentIcon
    ? getWeatherInfo(currentIcon.dataset.weatherCode).theme
    : "default";
  document.body.dataset.theme = theme;
}

// 3. Dates arrive as "2026-12-12". Turn them into friendly text.
function formatDates() {
  document.querySelectorAll("[data-date]").forEach((el) => {
    const [year, month, day] = el.dataset.date.split("-").map(Number);
    const date = new Date(year, month - 1, day); // avoids time zone shifts

    const options =
      el.dataset.format === "weekday"
        ? { weekday: "long" }
        : { month: "short", day: "numeric" };

    el.textContent = date.toLocaleDateString("en-US", options);
  });
}

// 4. Show the loading overlay when a search starts.
function setupLoader() {
  const loader = document.getElementById("loader");
  const showLoader = () => loader.classList.add("is-active");

  // Search form
  document.getElementById("search-form").addEventListener("submit", showLoader);

  // City choices and quick-pick chips (they have the class "js-loader")
  document.querySelectorAll("a.js-loader").forEach((link) => {
    link.addEventListener("click", (event) => {
      // Ignore ctrl/cmd/shift-clicks, which open a new tab
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.button !== 0) {
        return;
      }
      showLoader();
    });
  });

  // If the user presses the browser's Back button, hide the overlay again
  window.addEventListener("pageshow", (event) => {
    if (event.persisted) {
      loader.classList.remove("is-active");
    }
  });
}

setIcons();
setTheme();
formatDates();
setupLoader();