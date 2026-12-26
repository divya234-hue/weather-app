"""Beginner-level weather app that uses the OpenWeatherMap API."""

import os

import requests
from dotenv import load_dotenv

API_URL = "https://api.openweathermap.org/data/2.5/weather"
TIMEOUT_SECONDS = 10


class WeatherError(Exception):
    """An error with a friendly message that we can show to the user."""


def celsius_to_fahrenheit(celsius):
    return celsius * 9 / 5 + 32


def build_search(location):
    """Decide whether the user typed a ZIP code or a city name.

    ZIP examples: 10001 (USA is assumed), 302001,IN and E14,GB
    """
    parts = [part.strip() for part in location.split(",")]
    first_part = parts[0]
    has_digit = any(character.isdigit() for character in first_part)

    if has_digit and " " not in first_part:
        return {"zip": ",".join(parts)}
    return {"q": location}


def get_weather(location, api_key):
    """Ask OpenWeatherMap for the weather and return the JSON as a dictionary."""
    params = build_search(location)
    params["appid"] = api_key
    params["units"] = "metric"  # Celsius and metres per second

    # The original error is never printed because its text can contain the API key.
    try:
        response = requests.get(API_URL, params=params, timeout=TIMEOUT_SECONDS)

        if response.status_code == 200:
            return response.json()
    except requests.exceptions.Timeout:
        raise WeatherError("The request timed out. Please try again.")
    except requests.exceptions.ConnectionError:
        raise WeatherError("Could not connect. Please check your internet connection.")
    except requests.exceptions.RequestException:
        raise WeatherError("Something went wrong. Please try again.")

    if response.status_code == 401:
        raise WeatherError("Invalid API key. Please check the key in your .env file.")
    if response.status_code == 404:
        raise WeatherError("City not found. Please check the city name or ZIP code.")
    if response.status_code == 429:
        raise WeatherError("Too many requests. Please wait a minute and try again.")
    raise WeatherError(f"Weather service error (code {response.status_code}).")


def show_weather(data):
    """Print the weather details."""
    celsius = data["main"]["temp"]
    fahrenheit = celsius_to_fahrenheit(celsius)
    description = data["weather"][0]["description"].capitalize()

    print(f"\nWeather in {data['name']}, {data['sys'].get('country', '')}")
    print("-" * 35)
    print(f"Temperature : {celsius:.1f} °C / {fahrenheit:.1f} °F")
    print(f"Humidity    : {data['main']['humidity']}%")
    print(f"Condition   : {description}")
    print(f"Wind speed  : {data['wind']['speed']} m/s")


def ask_location():
    """Keep asking until the user types something."""
    while True:
        location = input("\nEnter a city name or ZIP code: ").strip()
        if location:
            return location
        print("Error: Input cannot be empty. Please try again.")


def main():
    load_dotenv()  # Reads the .env file
    api_key = os.getenv("OPENWEATHER_API_KEY", "").strip()

    print("===== Python Weather App =====")
    if not api_key or api_key == "your_api_key_here":
        print("Error: API key is missing. Add it to the .env file (see README.md).")
        return

    while True:
        location = ask_location()
        try:
            show_weather(get_weather(location, api_key))
        except WeatherError as error:
            print(f"Error: {error}")

        again = input("\nCheck another city? (y/n): ").strip().lower()
        if again not in ("y", "yes"):
            print("Goodbye!")
            break


if __name__ == "__main__":
    main()
