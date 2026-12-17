"""My Agent - <write your scenario name here>.

Follow the same layout as worked_example/trip_agent.py. Fill in every TODO.
Run the tests with:  pytest -q
"""
import requests
from langchain.agents import create_agent
from langchain_core.tools import tool
import os
from dotenv import load_dotenv
import math

# Load environment variables from .env file
load_dotenv()

# Gemini Model
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")  # Default model if not set in .env

# API URLs from environment variables
GEOCODE_URL = os.getenv("OPEN_METEO_GEOCODING_URL")
AIR_QUALITY_URL = os.getenv("OPEN_METEO_AIR_QUALITY_URL")
FLOOD_URL = os.getenv("OPEN_METEO_FLOOD_URL")
FORECAST_URL = os.getenv("OPEN_METEO_FORECAST_URL")
USGS_EARTHQUAKE_URL = os.getenv("USGS_EARTHQUAKE_URL")
SUNRISE_SUNSET_URL = os.getenv("SUNRISE_SUNSET_URL")

TIMEOUT = int(os.getenv("TIMEOUT", "10"))  # Default timeout if not set in .env

print("Gemini model:", GEMINI_MODEL)
print("Geocoding URL:", GEOCODE_URL)
print("Air Quality URL:", AIR_QUALITY_URL)
print("Flood URL:", FLOOD_URL)
print("Forecast URL:", FORECAST_URL)
print("USGS Earthquake URL:", USGS_EARTHQUAKE_URL)
print("Sunrise/Sunset URL:", SUNRISE_SUNSET_URL)


#-------------------------------------------------------------------------
# Set up done
#-------------------------------------------------------------------------


# ---------------- Part A + B: plain functions that call your APIs ----------------
# One fetch_... function per API endpoint. Each one:
#   - calls requests.get(URL, params={...}, timeout=TIMEOUT) and then raise_for_status()
#   - pulls ONLY the fields you need out of the JSON and returns a small dict or list
#   - raises ValueError when the reply has no usable data (unknown city, word, book...)

#-------------------------------------------------------------------------------
# this function fetches coordinates for a city using the Open-Meteo Geocoding API
#-------------------------------------------------------------------------------

def fetch_coordinates(city: str):
    """Get geographic coordinates for any city using Open-Meteo."""

    if not city or not city.strip():
        raise ValueError("City name cannot be empty.")

    params = {
        "name": city.strip(),
        "count": 5,
        "language": "en",
        "format": "json"
    }

    response = requests.get(
        GEOCODE_URL,
        params=params,
        timeout=TIMEOUT
    )

    response.raise_for_status()

    data = response.json()
    results = data.get("results")

    if not results:
        raise ValueError(f"No location found for {city}")

    locations = []

    for item in results:
        locations.append({
            "name": item.get("name"),
            "latitude": item.get("latitude"),
            "longitude": item.get("longitude"),
            "country": item.get("country"),
            "admin1": item.get("admin1")
        })

    return locations


#-------------------------------------------------------------------------------
# this function fetches air quality data for a given latitude and longitude using the Open-Meteo Air Quality API
#-------------------------------------------------------------------------------

def fetch_air_quality(latitude: float, longitude: float):
    """Fetch air quality information for a geographic location."""

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "us_aqi,pm2_5",
        "forecast_days": 2
    }

    response = requests.get(
        AIR_QUALITY_URL,
        params=params,
        timeout=TIMEOUT
    )

    response.raise_for_status()

    data = response.json()

    hourly = data.get("hourly")

    if not hourly:
        raise ValueError("No air quality data available.")

    return {
        "latitude": data.get("latitude"),
        "longitude": data.get("longitude"),
        "time": hourly.get("time"),
        "us_aqi": hourly.get("us_aqi"),
        "pm2_5": hourly.get("pm2_5")
    }

#--------------------------------------------------------------------------------
#this function provides outdoor activity advice based on the US AQI value and the type of activity
#--------------------------------------------------------------------------------

def activity_advice(us_aqi: float, activity: str):
    """Give outdoor activity advice based on US AQI."""

    activity = activity.lower().strip()

    if us_aqi <= 50:
        category = "Good"
        advice = "Air quality is satisfactory. Outdoor activities are generally safe."

    elif us_aqi <= 100:
        category = "Moderate"
        advice = "Air quality is acceptable. Sensitive individuals should take precautions."

    elif us_aqi <= 150:
        category = "Unhealthy for Sensitive Groups"
        advice = "Sensitive individuals should reduce prolonged outdoor exertion."

    elif us_aqi <= 200:
        category = "Unhealthy"
        advice = "Everyone should reduce prolonged or heavy outdoor exertion."

    elif us_aqi <= 300:
        category = "Very Unhealthy"
        advice = "Avoid outdoor physical activities where possible."

    else:
        category = "Hazardous"
        advice = "Avoid outdoor activities and remain indoors where possible."

    return {
        "aqi": us_aqi,
        "category": category,
        "activity": activity,
        "advice": advice
    }


#----------------------------------------------------------------------------
# this function fetches flood data for a given latitude and longitude using the Open-Meteo Flood API
#----------------------------------------------------------------------------

def fetch_flood_data(latitude: float, longitude: float):
    """Fetch river discharge data for a geographic location."""

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "river_discharge,river_discharge_mean",
        "past_days": 30,
        "forecast_days": 14
    }

    response = requests.get(
        FLOOD_URL,
        params=params,
        timeout=TIMEOUT
    )

    response.raise_for_status()

    data = response.json()

    daily = data.get("daily")

    if not daily:
        raise ValueError("No flood data available for this location.")

    return {
        "latitude": data.get("latitude"),
        "longitude": data.get("longitude"),
        "time": daily.get("time"),
        "river_discharge": daily.get("river_discharge"),
        "river_discharge_mean": daily.get("river_discharge_mean")
    }


#----------------------------------------------------------------------------
# this function estimates flood risk based on today's river discharge compared to typical flow
#----------------------------------------------------------------------------
def flood_risk(today: float, typical: float):
    """Estimate flood risk using discharge compared with typical flow."""

    if typical <= 0:
        raise ValueError("Typical river discharge must be greater than zero.")

    ratio = today / typical

    if ratio < 1.5:
        risk = "Low"
        advice = "River discharge is close to its typical level."

    elif ratio < 2.0:
        risk = "Moderate"
        advice = "River discharge is elevated. Monitor local conditions."

    elif ratio < 3.0:
        risk = "High"
        advice = "River discharge is significantly elevated. Follow local advisories."

    else:
        risk = "Very High"
        advice = "River discharge is substantially above typical levels. Follow official warnings."

    return {
        "current_discharge": today,
        "typical_discharge": typical,
        "ratio": round(ratio, 2),
        "risk": risk,
        "advice": advice
    }

#----------------------------------------------------------------------------
# this function fetches sunrise, sunset and golden-hour information for a given latitude and longitude using
#----------------------------------------------------------------------------
def fetch_sunrise_sunset(latitude: float, longitude: float):
    """Fetch sunrise, sunset and golden-hour information."""

    params = {
        "lat": latitude,
        "lng": longitude,
        "date": "today"
    }

    response = requests.get(
        SUNRISE_SUNSET_URL,
        params=params,
        timeout=TIMEOUT
    )

    response.raise_for_status()

    data = response.json()

    if not data or not data.get("sunrise") or not data.get("sunset"):
        raise ValueError("Sunrise or sunset data unavailable.")

    golden_hour = data.get("golden_hour", {})

    return {
        "date": data.get("date"),
        "timezone": data.get("tzid"),
        "sunrise": data.get("sunrise"),
        "sunset": data.get("sunset"),
        "morning_golden_hour": golden_hour.get("morning"),
        "evening_golden_hour": golden_hour.get("evening")
    }

#----------------------------------------------------------------------------
# this function fetches hourly cloud-cover forecast for a given latitude and longitude using the Open-Meteo Forecast API
#----------------------------------------------------------------------------

def fetch_cloud_cover(latitude: float, longitude: float):
    """Fetch hourly cloud-cover forecast."""

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "cloud_cover",
        "forecast_days": 2
    }

    response = requests.get(
        FORECAST_URL,
        params=params,
        timeout=TIMEOUT
    )

    response.raise_for_status()

    data = response.json()

    hourly = data.get("hourly")

    if not hourly or not hourly.get("time") or not hourly.get("cloud_cover"):
        raise ValueError("Cloud-cover data unavailable.")

    return {
        "time": hourly.get("time"),
        "cloud_cover": hourly.get("cloud_cover")
    }

#----------------------------------------------------------------------------
# this function estimates photography conditions using cloud cover data
#----------------------------------------------------------------------------

def shoot_score(cloud_cover: float):
    """Estimate photography conditions using cloud cover."""

    if not 0 <= cloud_cover <= 100:
        raise ValueError("Cloud cover must be between 0 and 100.")

    if cloud_cover <= 20:
        score = 9
        advice = "Mostly clear sky. Excellent potential for direct golden-hour light."

    elif cloud_cover <= 40:
        score = 10
        advice = "Some clouds may create beautiful colors and dramatic lighting."

    elif cloud_cover <= 60:
        score = 8
        advice = "Partly cloudy conditions. Good potential for atmospheric photography."

    elif cloud_cover <= 80:
        score = 5
        advice = "Cloudy conditions may reduce direct sunlight and golden-hour colors."

    else:
        score = 3
        advice = "Overcast conditions. Direct golden-hour colors may be limited."

    return {
        "cloud_cover": cloud_cover,
        "score": score,
        "advice": advice
    }

#----------------------------------------------------------------------------
# this function fetches recent earthquakes near a geographic location using the USGS Earthquake API
#----------------------------------------------------------------------------

def fetch_earthquakes(latitude: float, longitude: float,
                      radius_km: float = 300,
                      min_magnitude: float = 3):
    """Fetch recent earthquakes near a geographic location."""

    params = {
        "format": "geojson",
        "latitude": latitude,
        "longitude": longitude,
        "maxradiuskm": radius_km,
        "minmagnitude": min_magnitude,
        "orderby": "time"
    }

    response = requests.get(
        USGS_EARTHQUAKE_URL,
        params=params,
        timeout=TIMEOUT
    )

    response.raise_for_status()

    data = response.json()

    features = data.get("features")

    if features is None:
        raise ValueError("Invalid earthquake API response.")

    if not features:
        # raise ValueError("No earthquakes found for this location.")
        return []

    earthquakes = []

    for event in features:
        properties = event.get("properties", {})
        coordinates = event.get("geometry", {}).get("coordinates", [])

        if len(coordinates) < 3:
            continue

        earthquakes.append({
            "magnitude": properties.get("mag"),
            "place": properties.get("place"),
            "time": properties.get("time"),
            "longitude": coordinates[0],
            "latitude": coordinates[1],
            "depth_km": coordinates[2],
            "url": properties.get("url")
        })

    if not earthquakes:
        raise ValueError("No usable earthquake records found.")

    return earthquakes


def distance_km(lat1: float, lon1: float,
                lat2: float, lon2: float):
    """Calculate distance between two coordinates using Haversine."""

    earth_radius = 6371.0

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2)
        * math.sin(delta_lon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return round(earth_radius * c, 2)



# ---------------- Part C: tools ----------------
# Every tool: a clear name, type hints, and a docstring that tells the LLM WHEN to use it.
# Every tool returns a str. API tools catch requests.RequestException, ValueError and KeyError
# and return a string starting with "Error" - they must never crash the agent.

@tool
def my_api_tool_1(query: str) -> str:  # TODO: rename + real parameters
    """TODO"""
    raise NotImplementedError


@tool
def my_api_tool_2(query: str) -> str:  # TODO: rename + real parameters
    """TODO"""
    raise NotImplementedError


@tool
def my_local_tool(value: float) -> str:  # TODO: rename + real parameters; no internet
    """TODO"""
    raise NotImplementedError


TOOLS = [my_api_tool_1, my_api_tool_2, my_local_tool]
API_TOOLS = ["my_api_tool_1", "my_api_tool_2"]   # TODO: names of the tools that call an API
SAMPLE_INPUTS = {                                # TODO: one valid input for EVERY tool
    "my_api_tool_1": {},
    "my_api_tool_2": {},
    "my_local_tool": {},
}


# ---------------- Part D: the agent ----------------

SYSTEM_PROMPT = """TODO: who the agent is, when to use each tool (by name),
what order to use them in, and what to do when a tool returns an Error."""


def build_agent(model):
    """Create the LangChain tool-calling agent."""
    raise NotImplementedError  # TODO: create_agent(model, tools=TOOLS, system_prompt=SYSTEM_PROMPT)


def ask(agent, question):
    """Run one question. Returns (final answer text, list of tool names called in order)."""
    raise NotImplementedError  # TODO: copy the idea from the worked example


# ---------------- Part E: questions for the live run ----------------

LIVE_QUESTIONS = [
    "TODO: a simple question that needs ONE tool",
    "TODO: a harder question that needs at least TWO tools in a row",
    "TODO: a question that makes an API fail (a place, word or book that does not exist)",
]

# if __name__ == "__main__":

#     try:
#         result = fetch_coordinates("Lahore")

#         print("\nCoordinates:")
#         print(result)

#     except Exception as e:
#         print("Error:", e)

#testing the functions
if __name__ == "__main__":

    locations = fetch_coordinates("lahore")

    location = locations[0]

    print("\nLOCATION:")
    print(location)

    air_quality = fetch_air_quality(
        location["latitude"],
        location["longitude"]
    )

    print("\nAIR QUALITY:")
    print(air_quality)

    print("\nACTIVITY ADVICE:")

    result = activity_advice(92, "cycling")
    print(result)

    result = activity_advice(155, "running")
    print(result)

    print("\nFLOOD DATA:")

    locations = fetch_coordinates("Lahore")
    location = locations[0]

    flood = fetch_flood_data(
        location["latitude"],
        location["longitude"]
    )

    print(flood)

    print("\nFLOOD RISK:")

    result = flood_risk(300, 100)
    print(result)   
    print("\nGOLDEN HOUR PLANNER:")

    locations = fetch_coordinates("Lahore")
    location = locations[0]

    latitude = location["latitude"]
    longitude = location["longitude"]

    sun_data = fetch_sunrise_sunset(latitude, longitude)
    cloud_data = fetch_cloud_cover(latitude, longitude)

    print("\nSUNRISE AND SUNSET:")
    print(sun_data)

    print("\nCLOUD COVER:")
    print(cloud_data)

    print("\nPHOTOGRAPHY SCORE TEST:")
    print(shoot_score(35))
    print("\nEARTHQUAKE WATCH:")

    locations = fetch_coordinates("Islamabad")
    location = locations[0]

    earthquakes = fetch_earthquakes(
        location["latitude"],
        location["longitude"],
        radius_km=1000,
        min_magnitude=2
    )

    if not earthquakes:
        print("No earthquakes found in the selected area.")
    else:
        for earthquake in earthquakes[:5]:
            distance = distance_km(
                location["latitude"],
                location["longitude"],
                earthquake["latitude"],
                earthquake["longitude"]
            )

            print({
                "magnitude": earthquake["magnitude"],
                "place": earthquake["place"],
                "distance_km": distance,
                "depth_km": earthquake["depth_km"]
            })