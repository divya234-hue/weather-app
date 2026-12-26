# Python Weather App

A beginner-level command-line app that shows the current weather for any city or ZIP code, using the [OpenWeatherMap API](https://openweathermap.org/current).

## Features

- Search by city name or ZIP code
- Shows temperature (°C and °F), humidity, weather condition and wind speed
- Rejects empty input
- Shows clear messages for a wrong city, an invalid API key, a timeout or no internet
- Lets you check another city without restarting

## Project files

| File | Purpose |
|------|---------|
| `main.py` | The weather app |
| `test_main.py` | Automated tests |
| `SAMPLE_OUTPUT.md` | Sample output and test cases |
| `requirements.txt` | Python packages needed |
| `.env.example` | Template for your API key |
| `.gitignore` | Keeps the real `.env` file out of Git |

## Setup

You need Python 3.9 or newer. Run these commands inside the project folder.

**1. Install the packages**

```
python -m pip install -r requirements.txt
```

**2. Get a free API key**

1. Create an account at [openweathermap.org](https://home.openweathermap.org/users/sign_up) and confirm your email.
2. Copy your key from the [API keys page](https://home.openweathermap.org/api_keys).

A new key can take a couple of hours to start working. Until then the app says "Invalid API key".

**3. Create your `.env` file**

Windows PowerShell:

```
Copy-Item .env.example .env
```

macOS or Linux:

```
cp .env.example .env
```

Open `.env` and replace the placeholder with your key:

```
OPENWEATHER_API_KEY=your_api_key_here
```

Never share or upload `.env`. It is already listed in `.gitignore`.

## Run the app

```
python main.py
```

| To search for | Type |
|---------------|------|
| A city | `Jaipur` |
| A city in a specific country | `London,GB` |
| A US ZIP code | `10001` |
| A PIN or postal code in another country | `302001,IN` |

A ZIP code without a country code is treated as a US ZIP code, so add `,IN` for Indian PIN codes.

## Run the tests

```
python -m unittest -v
```

The tests use fake API responses, so they need no API key or internet connection.

## How it works

1. `load_dotenv()` reads the API key from `.env`.
2. `ask_location()` asks for a city or ZIP code until the input is not empty.
3. `get_weather()` calls the API with `requests` and returns the JSON as a dictionary.
4. `show_weather()` prints the result. Fahrenheit is calculated with `C * 9 / 5 + 32`.
5. If something goes wrong, `WeatherError` carries a friendly message to the user.
