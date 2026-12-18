# 🌍 Environmental Intelligence Agent

An AI-powered Environmental Intelligence Agent built using **Python, LangChain, and Google Gemini**. It uses tool calling to retrieve environmental information from public APIs and performs deterministic calculations using Python functions.

The agent can answer questions about air quality, outdoor activity safety, earthquake activity, estimated river flood risk, and golden-hour photography timings for different cities.

---

## 1. Features

The agent currently supports five tools:

| Tool | Type | Description |
|---|---|---|
| `get_air_quality` | API | Retrieves air quality information, including US AQI and PM2.5. |
| `get_activity_advice` | Local Python | Provides activity-specific recommendations based on AQI. |
| `get_earthquake_watch` | API | Retrieves nearby earthquake events and calculates their distances. |
| `get_flood_risk` | API | Estimates river flood risk using current and historical discharge data. |
| `get_golden_hour` | API | Retrieves sunrise, sunset, golden-hour timings, and cloud-cover forecasts. |

### Example Questions

- What is the air quality in Lahore?
- Is it safe to go cycling outdoors in Islamabad today?
- Show me recent earthquake activity near Islamabad.
- What is the estimated river flood risk in Lahore?
- What are today's sunrise, sunset, and golden-hour timings in Lahore?

The agent uses Gemini to decide which tools are required and can execute multiple tools sequentially when necessary.

---

## 2. Technologies Used

- Python 3.10+
- LangChain
- LangChain Google GenAI
- Google Gemini 2.5 Flash
- Requests
- Python Dotenv
- Pytest

---

## 3. Public APIs Used

All environmental data APIs used in this project are publicly accessible. They do not require API keys.

### 3.1 Open-Meteo Geocoding API

**Purpose:** Converts a city name into geographic coordinates.

Base URL:

https://geocoding-api.open-meteo.com/v1/search

Example request:

```text
https://geocoding-api.open-meteo.com/v1/search?name=Lahore&count=1
```

Parameters used:

- `name`: City name
- `count`: Number of matching locations
- `language`: Response language
- `format`: Response format

### 3.2 Open-Meteo Air Quality API

**Purpose:** Retrieves air quality information.

Base URL:

https://air-quality-api.open-meteo.com/v1/air-quality

Example request:

```text
https://air-quality-api.open-meteo.com/v1/air-quality?latitude=31.55&longitude=74.34&hourly=us_aqi,pm2_5&forecast_days=2
```

Parameters used:

- `latitude`: Geographic latitude
- `longitude`: Geographic longitude
- `hourly`: Requested hourly variables
- `forecast_days`: Number of forecast days

Data used:

- US AQI
- PM2.5 concentration

### 3.3 Open-Meteo Flood API

**Purpose:** Retrieves river discharge and historical discharge information for flood-risk estimation.

Base URL:

https://flood-api.open-meteo.com/v1/flood

Example request:

```text
https://flood-api.open-meteo.com/v1/flood?latitude=27.7&longitude=68.86&daily=river_discharge,river_discharge_mean&past_days=30&forecast_days=14
```

Parameters used:

- `latitude`
- `longitude`
- `daily`: River discharge variables
- `past_days`: Historical data period
- `forecast_days`: Forecast period

Data used:

- River discharge
- Mean river discharge

**Note:** The flood-risk categories in this project are educational heuristics, not official flood warnings. The nearest model grid cell may not represent the actual condition of a nearby river.

### 3.4 Open-Meteo Forecast API

**Purpose:** Retrieves hourly cloud-cover forecasts for photography planning.

Base URL:

https://api.open-meteo.com/v1/forecast

Example request:

```text
https://api.open-meteo.com/v1/forecast?latitude=31.55&longitude=74.34&hourly=cloud_cover&forecast_days=7
```

Parameters used:

- `latitude`
- `longitude`
- `hourly`: Cloud-cover variable
- `forecast_days`: Forecast period

Data used:

- Hourly cloud cover

### 3.5 USGS Earthquake API

**Purpose:** Retrieves earthquake events around a specified geographic location.

Base URL:

https://earthquake.usgs.gov/fdsnws/event/1/query

Example request:

```text
https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&latitude=33.7&longitude=73.0&maxradiuskm=300&minmagnitude=3
```

Parameters used:

- `format`: GeoJSON
- `latitude`: Search-center latitude
- `longitude`: Search-center longitude
- `maxradiuskm`: Maximum search radius
- `minmagnitude`: Minimum earthquake magnitude

Data used:

- Magnitude
- Location
- Event time
- Epicenter coordinates
- Depth
- Event URL

The Haversine formula is implemented in Python to calculate the distance between the selected city and earthquake epicenters.

### 3.6 Sunrise-Sunset API

**Purpose:** Retrieves sunrise, sunset, and golden-hour timings.

Base URL:

https://api.sunrise-sunset.org/v2

Example request:

```text
https://api.sunrise-sunset.org/v2?lat=31.55&lng=74.34
```

Parameters used:

- `lat`: Latitude
- `lng`: Longitude
- `date`: Requested date

Data used:

- Sunrise
- Sunset
- Morning golden hour
- Evening golden hour
- Timezone information

**Attribution:** Sun data by Sunrise-Sunset.org.

---

## 4. Environment Variables

The application uses a `.env` file to store configuration values.

Create a file named `.env` in the project root directory.

### Example `.env` file

```env
# =================================
# GEMINI CONFIGURATION
# =================================

GOOGLE_API_KEY=your_google_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash


# =================================
# API CONFIGURATION
# =================================

OPEN_METEO_GEOCODING_URL=https://geocoding-api.open-meteo.com/v1/search

OPEN_METEO_AIR_QUALITY_URL=https://air-quality-api.open-meteo.com/v1/air-quality

OPEN_METEO_FLOOD_URL=https://flood-api.open-meteo.com/v1/flood

OPEN_METEO_FORECAST_URL=https://api.open-meteo.com/v1/forecast

USGS_EARTHQUAKE_URL=https://earthquake.usgs.gov/fdsnws/event/1/query

SUNRISE_SUNSET_URL=https://api.sunrise-sunset.org/v2


# =================================
# APPLICATION CONFIGURATION
# =================================

TIMEOUT=10
```

### Environment Variable Description

| Variable | Description |
|---|---|
| `GOOGLE_API_KEY` | API key required to access Google Gemini. |
| `GEMINI_MODEL` | Gemini model name used by the application. |
| `OPEN_METEO_GEOCODING_URL` | Open-Meteo Geocoding endpoint. |
| `OPEN_METEO_AIR_QUALITY_URL` | Open-Meteo Air Quality endpoint. |
| `OPEN_METEO_FLOOD_URL` | Open-Meteo Flood endpoint. |
| `OPEN_METEO_FORECAST_URL` | Open-Meteo Weather Forecast endpoint. |
| `USGS_EARTHQUAKE_URL` | USGS Earthquake endpoint. |
| `SUNRISE_SUNSET_URL` | Sunrise-Sunset endpoint. |
| `TIMEOUT` | Maximum HTTP request timeout in seconds. |

**Important:**

- Only Google Gemini requires an API key in this project.
- Open-Meteo, USGS, and Sunrise-Sunset endpoints are used without API keys.
- Keep `.env` private.
- Never commit your Google API key to GitHub.
- The query parameters are generated by the application, not stored in the environment variables.

---

## 5. Project Structure

```text
Environmental_Intelligence_Agent/
│
├── my_agent.py
│   └── API functions, Python tools, system prompt,
│       agent creation, and ask() function.
│
├── run_live.py
│   └── Runs the agent with the real Gemini model.
│
├── live_llm.py
│   └── Gemini model configuration.
│
├── test_my_agent.py
│   └── Custom offline tests using monkeypatch.
│
├── test_structure.py
│   └── Instructor-provided structural tests.
│
├── fake_llm.py
│   └── Fake LLM for offline tool-calling tests.
│
├── pytest_output.txt
│   └── Saved automated test results.
│
├── report.md
│   └── Assignment report and Part F answers.
│
├── requirements.txt
│   └── Python dependencies.
│
├── .env
│   └── Private environment configuration.
│
├── .gitignore
│   └── Excludes environment files and generated caches.
│
└── README.md
    └── Project documentation.
```

---

## 6. Installation and Setup

### Prerequisites

- Python 3.10 or newer
- Internet connection
- Google Gemini API key

### Step 1: Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd Environmental_Intelligence_Agent
```

Alternatively, download and extract the project ZIP.

### Step 2: Create a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
```

### Step 3: Activate the virtual environment

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, you can temporarily allow activation for the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate again:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Step 5: Configure environment variables

Create `.env` in the project root and add the configuration shown in Section 4.

Obtain a Gemini API key from:

https://aistudio.google.com/apikey

Replace:

```env
GOOGLE_API_KEY=your_google_gemini_api_key
```

with your actual key.

### Step 6: Verify configuration

Run:

```powershell
python check_env.py
```

Check that your Gemini model and API endpoint configuration are loaded correctly.

---

## 7. Running the Agent

To run the live Environmental Intelligence Agent:

```powershell
python run_live.py
```

The application will:

1. Load environment variables.
2. Initialize the Gemini model.
3. Create the LangChain agent.
4. Submit predefined questions.
5. Allow Gemini to select the appropriate tools.
6. Execute API and local Python tools.
7. Display tool calls, tool results, and final answers.

### Example Interaction

Question:

```text
Is it safe to go cycling outdoors in Lahore today?
```

Expected execution flow:

```text
User Question
     |
     v
Gemini LLM
     |
     v
get_air_quality
     |
     v
AQI and PM2.5 Results
     |
     v
get_activity_advice
     |
     v
Activity-Specific Recommendation
     |
     v
Final Answer
```

The actual results depend on the API response and forecast data.

---

## 8. Running Automated Tests

The project includes offline automated tests.

Run:

```powershell
python -m pytest -q
```

To save the test output:

```powershell
python -m pytest -q | Tee-Object -FilePath pytest_output.txt
```

### Test Coverage

The tests verify:

- Minimum number of registered tools.
- API and local tool registration.
- Tool descriptions.
- API timeout configuration.
- API failure handling.
- Local tools working without internet.
- System prompt configuration.
- Passing API errors back to the LLM.
- Sequential tool calling.
- Custom tests using monkeypatch.

### Latest Test Result

```text
........... [100%]

11 passed
```

The tests use a fake LLM and mocked HTTP responses, so they do not require a live Gemini request or internet access.

---

## 9. Error Handling

The application includes error handling for common API problems.

Examples include:

- Invalid city names.
- Missing API results.
- Network connection failures.
- HTTP request errors.
- Missing response fields.
- Invalid input values.

API tools return error messages beginning with `Error` rather than allowing handled API failures to crash the agent.

The LLM receives these errors and can provide a user-friendly explanation.

---

## 10. Important Limitations

1. **Air Quality:** The current implementation selects the first returned hourly value. It should be aligned with the current local timestamp before being treated as a real-time observation.

2. **Flood Risk:** Flood categories use classroom-defined discharge ratios and are not official flood warnings.

3. **Earthquake Watch:** Results depend on the configured search radius and minimum magnitude.

4. **Golden Hour:** Cloud cover is forecast data and may not represent actual sky conditions during the golden-hour window.

5. **External APIs:** API availability, response formats, and data freshness depend on third-party services.

6. **LLM Responses:** Gemini may interpret tool results incorrectly. Important numerical values and recommendations should be checked against the returned tool data.

---

## 11. Security and Git Configuration

The `.gitignore` file should contain:

```gitignore
venv/
.env
__pycache__/
.pytest_cache/
*.pyc
```

Do not upload:

- `.env`
- Gemini API keys
- Virtual environment folders
- Python cache files

If sharing the project, provide the `.env` template in this README rather than sharing your actual credentials.

---

## 12. Future Improvements

Potential improvements include:

- Aligning AQI readings with the current local time.
- Scoring cloud cover specifically during golden-hour windows.
- Adding more environmental data sources.
- Integrating official local weather and flood warnings.
- Adding historical environmental trend analysis.
- Improving tool validation and response schemas.
- Building a web interface for interactive environmental queries.

---

## 13. Conclusion

The Environmental Intelligence Agent demonstrates how Large Language Models, LangChain tool calling, public APIs, and deterministic Python functions can work together to build an intelligent environmental information system.

The project explores practical agentic AI concepts, including dynamic tool selection, sequential tool execution, API integration, error handling, and offline testing.

**Built as part of AI Engineering Training.**