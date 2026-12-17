"""WORKED EXAMPLE - Class Trip Planner Agent. Read it, run it, copy its layout. Not one of the 6 scenarios."""
import requests
from langchain.agents import create_agent
from langchain_core.tools import tool

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
RATES_URL = "https://open.er-api.com/v6/latest/{base}"
TIMEOUT = 10


# ---------------- Part A: weather API ----------------

def fetch_coordinates(city):
    """City name -> {"name", "country", "latitude", "longitude"}. Raises ValueError if not found."""
    response = requests.get(GEOCODE_URL, params={"name": city, "count": 1}, timeout=TIMEOUT)
    response.raise_for_status()
    results = response.json().get("results")
    if not results:
        raise ValueError(f"City not found: {city}")
    place = results[0]
    return {"name": place["name"], "country": place.get("country", ""),
            "latitude": place["latitude"], "longitude": place["longitude"]}


def fetch_forecast(latitude, longitude, days=3):
    """Daily forecast -> list of {"date", "max_temp", "min_temp", "rain_chance"}."""
    if not 1 <= days <= 16:
        raise ValueError("days must be between 1 and 16")
    params = {
        "latitude": latitude, "longitude": longitude, "forecast_days": days, "timezone": "auto",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
    }
    response = requests.get(FORECAST_URL, params=params, timeout=TIMEOUT)
    response.raise_for_status()
    daily = response.json()["daily"]
    return [
        {"date": date, "max_temp": hi, "min_temp": lo, "rain_chance": rain}
        for date, hi, lo, rain in zip(daily["time"], daily["temperature_2m_max"],
                                      daily["temperature_2m_min"], daily["precipitation_probability_max"])
    ]


# ---------------- Part B: currency API ----------------

def fetch_rate(from_currency, to_currency):
    """Exchange rate for 1 unit of from_currency in to_currency."""
    base, target = from_currency.upper(), to_currency.upper()
    response = requests.get(RATES_URL.format(base=base), timeout=TIMEOUT)
    response.raise_for_status()
    data = response.json()
    if data.get("result") != "success":
        raise ValueError(f"Unknown currency: {base}")
    if target not in data["rates"]:
        raise ValueError(f"Unknown currency: {target}")
    return data["rates"][target]


# ---------------- Part C: tools ----------------

def day_score(max_temp, rain_chance):
    """0-100 comfort score: lose 0.6 per % rain chance and 4 per degree outside 15-30 C."""
    score = 100 - 0.6 * rain_chance
    if max_temp > 30:
        score -= 4 * (max_temp - 30)
    elif max_temp < 15:
        score -= 4 * (15 - max_temp)
    return max(0, min(100, round(score)))


@tool
def get_weather_forecast(city: str, days: int = 3) -> str:
    """Get the daily weather forecast for a city: max/min temperature (C), rain chance (%)
    and a 0-100 trip score for each day (higher is better). Use for any weather question."""
    try:
        place = fetch_coordinates(city)
        forecast = fetch_forecast(place["latitude"], place["longitude"], days)
    except (requests.RequestException, ValueError, KeyError) as err:
        return f"Error: could not get weather for {city}: {err}"
    lines = [f"Forecast for {place['name']}, {place['country']}:"]
    for d in forecast:
        lines.append(f"{d['date']}: max {d['max_temp']}C, min {d['min_temp']}C, "
                     f"rain {d['rain_chance']}%, score {day_score(d['max_temp'], d['rain_chance'])}")
    return "\n".join(lines)


@tool
def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    """Convert money between currencies using live rates. Use 3-letter codes like USD, PKR, SAR."""
    try:
        rate = fetch_rate(from_currency, to_currency)
    except (requests.RequestException, ValueError) as err:
        return f"Error: could not convert: {err}"
    return f"{amount} {from_currency.upper()} = {round(amount * rate, 2)} {to_currency.upper()} (rate {rate})"


@tool
def trip_cost(num_students: int, cost_per_student: float, fixed_cost: float) -> str:
    """Total trip cost = num_students * cost_per_student + fixed_cost (bus, guide).
    All amounts must already be in the SAME currency."""
    if num_students <= 0 or cost_per_student < 0 or fixed_cost < 0:
        return "Error: numbers must be positive"
    total = num_students * cost_per_student + fixed_cost
    return f"Total: {round(total, 2)} (per student: {round(total / num_students, 2)})"


TOOLS = [get_weather_forecast, convert_currency, trip_cost]
API_TOOLS = ["get_weather_forecast", "convert_currency"]          # tools that call an API
SAMPLE_INPUTS = {                                                   # one valid input per tool
    "get_weather_forecast": {"city": "Murree", "days": 3},
    "convert_currency": {"amount": 12, "from_currency": "USD", "to_currency": "PKR"},
    "trip_cost": {"num_students": 30, "cost_per_student": 3360, "fixed_cost": 45000},
}
LIVE_QUESTIONS = [                                                  # Part E: simple, multi-tool, failure
    "What will the weather be in Murree for the next 3 days?",
    "Murree or Nathia Gali in the next 3 days for 30 students? Entry is 12 USD each and the bus "
    "is PKR 45,000. Pick the best city and day and give the total in PKR.",
    "Plan a trip to Atlantisville tomorrow.",
]


# ---------------- Part D: the agent ----------------

SYSTEM_PROMPT = """You are a field trip planner for a Pakistani school.
- Always use get_weather_forecast for weather. Never guess the weather.
- Compare cities and days with the trip score; recommend the highest.
- Convert every cost to PKR with convert_currency BEFORE using trip_cost.
- If a tool returns an Error, tell the user what failed instead of inventing data.
- Finish with: best city, best date, its score, and the total cost in PKR."""


def build_agent(model):
    """Create the LangChain tool-calling agent."""
    return create_agent(model, tools=TOOLS, system_prompt=SYSTEM_PROMPT)


def ask(agent, question):
    """Run one question. Returns (final answer text, list of tool names called in order)."""
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    tools_used = [call["name"] for msg in result["messages"] for call in getattr(msg, "tool_calls", []) or []]
    return result["messages"][-1].content, tools_used
