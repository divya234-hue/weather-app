# Sample Output and Test Cases

## Sample output

The weather values below are example data from a local test server, not live readings. Your values will be different.

**City name, then a ZIP code**

```
===== Python Weather App =====

Enter a city name or ZIP code: Jaipur

Weather in Jaipur, IN
-----------------------------------
Temperature : 24.6 °C / 76.3 °F
Humidity    : 41%
Condition   : Haze
Wind speed  : 2.57 m/s

Check another city? (y/n): y

Enter a city name or ZIP code: 10001

Weather in New York, US
-----------------------------------
Temperature : 3.2 °C / 37.8 °F
Humidity    : 65%
Condition   : Light rain
Wind speed  : 5.14 m/s

Check another city? (y/n): n
Goodbye!
```

**Error messages**

| Situation | Message |
|-----------|---------|
| Empty input | `Error: Input cannot be empty. Please try again.` |
| City not found | `Error: City not found. Please check the city name or ZIP code.` |
| Invalid API key | `Error: Invalid API key. Please check the key in your .env file.` |
| Missing API key | `Error: API key is missing. Add it to the .env file (see README.md).` |
| Timeout | `Error: The request timed out. Please try again.` |
| No internet | `Error: Could not connect. Please check your internet connection.` |

## Test cases

All 24 automated tests in `test_main.py` pass. This table links each requirement to its tests.

| # | Requirement | Input or situation | Expected result | Test |
|---|-------------|--------------------|-----------------|------|
| 1 | City name | `New York` | Searched as a city | `test_city_name` |
| 2 | ZIP code | `10001` and `302001, IN` | Searched as a ZIP code | `test_zip_code`, `test_zip_code_with_country_and_space` |
| 3 | Fetch JSON data | API returns 200 | JSON returned as a dictionary | `test_success_returns_json_data` |
| 4 | Show all weather details | `Jaipur` | °C, °F, humidity, condition and wind speed | `test_shows_every_required_value` |
| 5 | Celsius to Fahrenheit | 0, 100, -40 | 32, 212, -40 | `TestTemperature` (3 tests) |
| 6 | City not found | API returns 404 | "City not found" | `test_city_not_found` |
| 7 | Invalid API key | API returns 401 | "Invalid API key" | `test_invalid_api_key` |
| 8 | Network timeout | No reply in time | "The request timed out" | `test_timeout`, `test_timeout_while_connecting` |
| 9 | No internet | Connection fails | "Could not connect" | `test_no_internet` |
| 10 | Empty input | Enter, or only spaces | Rejected, then asks again | `test_empty_and_blank_input_is_rejected` |
| 11 | Another city | `y`, then `London` | Shows the second city | `test_can_check_another_city` |
| 12 | Continue after an error | `Wrongcity`, `y`, `Jaipur` | Error, then weather | `test_app_continues_after_an_error` |
| 13 | Missing API key | Empty or placeholder key | "API key is missing" | `test_missing_api_key`, `test_placeholder_api_key` |
