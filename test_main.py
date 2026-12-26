"""Automated tests for the weather app.

Run with:  python -m unittest -v

The internet call (requests.get) is replaced with a fake one, so these tests
need neither an API key nor an internet connection.
"""

import io
import os
import unittest
from contextlib import redirect_stdout
from unittest.mock import Mock, patch

import requests

import main

SAMPLE_DATA = {
    "name": "Jaipur",
    "sys": {"country": "IN"},
    "main": {"temp": 25.0, "humidity": 40},
    "weather": [{"description": "clear sky"}],
    "wind": {"speed": 3.5},
}


def fake_response(status_code, data=None):
    """Create a pretend API response."""
    response = Mock()
    response.status_code = status_code
    response.json.return_value = data
    return response


def run_app(answers, api_key="test-key", **fake_get):
    """Run the whole app with typed answers and return everything it printed."""
    output = io.StringIO()
    with patch.dict(os.environ, {"OPENWEATHER_API_KEY": api_key}), \
            patch("main.load_dotenv"), \
            patch("builtins.input", side_effect=answers), \
            patch("main.requests.get", **fake_get), \
            redirect_stdout(output):
        main.main()
    return output.getvalue()


class TestTemperature(unittest.TestCase):
    def test_freezing_point(self):
        self.assertEqual(main.celsius_to_fahrenheit(0), 32)

    def test_boiling_point(self):
        self.assertEqual(main.celsius_to_fahrenheit(100), 212)

    def test_negative_temperature(self):
        self.assertEqual(main.celsius_to_fahrenheit(-40), -40)


class TestSearchParameters(unittest.TestCase):
    def test_city_name(self):
        self.assertEqual(main.build_search("New York"), {"q": "New York"})

    def test_zip_code(self):
        self.assertEqual(main.build_search("10001"), {"zip": "10001"})

    def test_zip_code_with_country_and_space(self):
        self.assertEqual(main.build_search("302001, IN"), {"zip": "302001,IN"})

    def test_postcode_with_letters(self):
        self.assertEqual(main.build_search("E14,GB"), {"zip": "E14,GB"})

    def test_city_name_containing_a_number(self):
        self.assertEqual(
            main.build_search("6th of October City"), {"q": "6th of October City"}
        )


class TestGetWeather(unittest.TestCase):
    def check_error(self, expected_text, **fake_get):
        with patch("main.requests.get", **fake_get):
            with self.assertRaises(main.WeatherError) as caught:
                main.get_weather("Jaipur", "test-key")
        self.assertIn(expected_text, str(caught.exception))

    def test_success_returns_json_data(self):
        with patch("main.requests.get", return_value=fake_response(200, SAMPLE_DATA)):
            self.assertEqual(main.get_weather("Jaipur", "test-key"), SAMPLE_DATA)

    def test_request_has_key_metric_units_and_timeout(self):
        with patch("main.requests.get", return_value=fake_response(200, {})) as get:
            main.get_weather("Jaipur", "test-key")
        sent = get.call_args.kwargs
        self.assertEqual(
            sent["params"], {"q": "Jaipur", "appid": "test-key", "units": "metric"}
        )
        self.assertGreater(sent["timeout"], 0)

    def test_city_not_found(self):
        self.check_error("City not found", return_value=fake_response(404))

    def test_invalid_api_key(self):
        self.check_error("Invalid API key", return_value=fake_response(401))

    def test_too_many_requests(self):
        self.check_error("Too many requests", return_value=fake_response(429))

    def test_other_server_error(self):
        self.check_error("500", return_value=fake_response(500))

    def test_timeout(self):
        self.check_error("timed out", side_effect=requests.exceptions.ReadTimeout)

    def test_timeout_while_connecting(self):
        self.check_error("timed out", side_effect=requests.exceptions.ConnectTimeout)

    def test_no_internet(self):
        self.check_error(
            "internet connection", side_effect=requests.exceptions.ConnectionError
        )

    def test_unreadable_response(self):
        response = fake_response(200)
        response.json.side_effect = requests.exceptions.JSONDecodeError("bad", "", 0)
        self.check_error("Something went wrong", return_value=response)


class TestWholeApp(unittest.TestCase):
    def test_shows_every_required_value(self):
        output = run_app(["Jaipur", "n"], return_value=fake_response(200, SAMPLE_DATA))
        for text in ["Jaipur, IN", "25.0 °C", "77.0 °F", "40%", "Clear sky", "3.5 m/s"]:
            self.assertIn(text, output)

    def test_empty_and_blank_input_is_rejected(self):
        output = run_app(
            ["", "   ", "Jaipur", "n"], return_value=fake_response(200, SAMPLE_DATA)
        )
        self.assertEqual(output.count("cannot be empty"), 2)
        self.assertIn("Jaipur, IN", output)

    def test_can_check_another_city(self):
        london = dict(SAMPLE_DATA, name="London", sys={"country": "GB"})
        output = run_app(
            ["Jaipur", "y", "London", "n"],
            side_effect=[fake_response(200, SAMPLE_DATA), fake_response(200, london)],
        )
        self.assertIn("Jaipur, IN", output)
        self.assertIn("London, GB", output)
        self.assertIn("Goodbye", output)

    def test_app_continues_after_an_error(self):
        output = run_app(
            ["Wrongcity", "y", "Jaipur", "n"],
            side_effect=[fake_response(404), fake_response(200, SAMPLE_DATA)],
        )
        self.assertIn("City not found", output)
        self.assertIn("Jaipur, IN", output)

    def test_missing_api_key(self):
        self.assertIn("API key is missing", run_app([], api_key=""))

    def test_placeholder_api_key(self):
        self.assertIn("API key is missing", run_app([], api_key="your_api_key_here"))


if __name__ == "__main__":
    unittest.main()
