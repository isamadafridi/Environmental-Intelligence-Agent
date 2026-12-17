"""Graded tests. Run with:  pytest -q   (offline: no API key, no internet)."""
import pytest
import requests

import trip_agent as ta
from fake_llm import ScriptedChatModel, call, final

GEO = {"results": [{"name": "Murree", "country": "Pakistan", "latitude": 33.9, "longitude": 73.39}]}
FORECAST = {"daily": {"time": ["2026-12-15", "2026-12-16", "2026-12-17"],
                      "temperature_2m_max": [12.0, 16.5, 9.0],
                      "temperature_2m_min": [2.0, 4.0, -1.0],
                      "precipitation_probability_max": [10, 0, 80]}}
RATES = {"result": "success", "base_code": "USD", "rates": {"USD": 1, "PKR": 280.0, "SAR": 3.75}}


class FakeResponse:
    def __init__(self, data, status=200):
        self.data, self.status = data, status

    def json(self):
        return self.data

    def raise_for_status(self):
        if self.status >= 400:
            raise requests.HTTPError(f"HTTP {self.status}")


@pytest.fixture
def fake_api(monkeypatch):
    """Replace requests.get with canned replies and record every URL called."""
    calls = []

    def fake_get(url, params=None, timeout=None):
        calls.append({"url": url, "params": params, "timeout": timeout})
        if "geocoding" in url:
            return FakeResponse(GEO if params["name"] == "Murree" else {})
        if "forecast" in url:
            return FakeResponse(FORECAST)
        if "er-api" in url:
            return FakeResponse(RATES if url.endswith("/USD") else {"result": "error"})
        raise AssertionError(f"unexpected URL {url}")

    monkeypatch.setattr(ta.requests, "get", fake_get)
    return calls


# ---- Part A ----
def test_fetch_coordinates(fake_api):
    assert ta.fetch_coordinates("Murree") == {"name": "Murree", "country": "Pakistan",
                                              "latitude": 33.9, "longitude": 73.39}
    assert fake_api[0]["timeout"] is not None            # never call an API without a timeout


def test_fetch_coordinates_unknown_city(fake_api):
    with pytest.raises(ValueError):
        ta.fetch_coordinates("Atlantisville")


def test_fetch_forecast(fake_api):
    days = ta.fetch_forecast(33.9, 73.39, days=3)
    assert days[1] == {"date": "2026-12-16", "max_temp": 16.5, "min_temp": 4.0, "rain_chance": 0}
    assert fake_api[0]["params"]["forecast_days"] == 3
    with pytest.raises(ValueError):
        ta.fetch_forecast(33.9, 73.39, days=30)


# ---- Part B ----
def test_fetch_rate(fake_api):
    assert ta.fetch_rate("usd", "pkr") == 280.0
    with pytest.raises(ValueError):
        ta.fetch_rate("USD", "XYZ")
    with pytest.raises(ValueError):
        ta.fetch_rate("ABC", "PKR")


# ---- Part C ----
def test_day_score():
    assert ta.day_score(20, 0) == 100
    assert ta.day_score(16.5, 0) == 100
    assert ta.day_score(12, 10) == 82                    # 100 - 6 - 12
    assert ta.day_score(35, 50) == 50                    # 100 - 30 - 20
    assert ta.day_score(0, 100) == 0                     # never below 0


def test_tools_have_names_and_descriptions():
    names = {t.name for t in ta.TOOLS}
    assert names == {"get_weather_forecast", "convert_currency", "trip_cost"}
    assert all(len(t.description) > 30 for t in ta.TOOLS)   # the LLM reads these


def test_weather_tool_output(fake_api):
    text = ta.get_weather_forecast.invoke({"city": "Murree", "days": 3})
    assert "2026-12-16" in text and "score 100" in text


def test_tools_return_errors_instead_of_crashing(fake_api):
    assert ta.get_weather_forecast.invoke({"city": "Atlantisville"}).startswith("Error")
    assert ta.convert_currency.invoke({"amount": 5, "from_currency": "USD",
                                       "to_currency": "XYZ"}).startswith("Error")
    assert ta.trip_cost.invoke({"num_students": 0, "cost_per_student": 1,
                                "fixed_cost": 1}).startswith("Error")


def test_convert_and_cost_tools(fake_api):
    assert "3360.0 PKR" in ta.convert_currency.invoke({"amount": 12, "from_currency": "USD",
                                                       "to_currency": "PKR"})
    assert "Total: 145800" in ta.trip_cost.invoke({"num_students": 30, "cost_per_student": 3360,
                                                    "fixed_cost": 45000})


# ---- Part D ----
def test_agent_runs_tools_in_order(fake_api):
    model = ScriptedChatModel(replies=[
        call("get_weather_forecast", city="Murree", days=3),
        call("convert_currency", amount=12, from_currency="USD", to_currency="PKR"),
        call("trip_cost", num_students=30, cost_per_student=3360, fixed_cost=45000),
        final("Go to Murree on 2026-12-16 (score 100). Total PKR 145,800."),
    ], seen=[])
    answer, tools_used = ta.ask(ta.build_agent(model), "Plan a Murree trip for 30 students")
    assert tools_used == ["get_weather_forecast", "convert_currency", "trip_cost"]
    assert "145,800" in answer
    last_prompt = " ".join(str(m.content) for m in model.seen[-1])
    assert "Total: 145800" in last_prompt                 # the model saw the real tool result
    assert "field trip planner" in str(model.seen[0][0].content)   # system prompt was used


def test_agent_survives_failed_api(fake_api):
    model = ScriptedChatModel(replies=[
        call("get_weather_forecast", city="Atlantisville"),
        final("Sorry, I could not find Atlantisville."),
    ], seen=[])
    answer, _ = ta.ask(ta.build_agent(model), "Trip to Atlantisville?")
    assert "could not" in answer
    assert "Error" in str(model.seen[-1][-1].content)     # error reached the model, no crash


def test_system_prompt_rules():
    p = ta.SYSTEM_PROMPT.lower()
    assert "get_weather_forecast" in p and "pkr" in p and "error" in p
