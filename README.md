# 🌍 Environmental Intelligence Agent

An AI-powered Environmental Intelligence Agent built using **Python, LangChain, Groq, and Streamlit**.

The agent uses LLM-based tool calling to retrieve environmental information from public APIs and performs deterministic calculations using local Python functions.

It can answer questions about air quality, outdoor activity safety, earthquake activity, estimated river flood risk, and golden-hour photography timings for different cities.

**Developed by Abdul Samad Afridi**  
**AI Engineering Training Project**

---

## 1. Project Overview

The Environmental Intelligence Agent demonstrates how Large Language Models (LLMs), external APIs, and Python functions can work together to build an intelligent, tool-calling AI system.

Users can ask environmental questions in natural language. Groq determines which tools are required, LangChain executes those tools, and the LLM uses their results to generate a response.

The project includes an interactive Streamlit interface for submitting questions, viewing responses, and inspecting executed tools.

### Key Features

- Natural-language environmental queries.
- LLM-based tool selection using Groq.
- Integration with public environmental APIs.
- Sequential execution of multiple tools.
- Deterministic calculations using Python.
- API error handling.
- Offline automated testing using Pytest and a fake LLM.
- Interactive Streamlit chat interface.
- Conversation history during the active session.
- Display of tools executed by the agent.
- Custom forest-monitoring background image.
- Separate CSS file for interface styling.
- Maximum of three questions per Streamlit session for learning and testing.

### Example Questions

- What is the air quality in Lahore?
- Is it safe to go cycling outdoors in Islamabad today?
- Show me recent earthquake activity near Islamabad.
- What is the estimated river flood risk in Lahore?
- What are today's sunrise, sunset, and golden-hour timings in Lahore?

---

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.10+ | Application development |
| LangChain | Agent creation and tool execution |
| LangChain Groq | Groq LLM integration |
| Groq | LLM and tool selection |
| OpenAI GPT-OSS 20B | Configured Groq model |
| Streamlit | Interactive web interface |
| Requests | HTTP API communication |
| Python Dotenv | Environment configuration |
| Open-Meteo APIs | Geocoding, air quality, flood, and weather data |
| USGS Earthquake API | Earthquake information |
| Sunrise-Sunset API | Sunrise, sunset, and golden-hour information |
| Pytest | Automated testing |
| CSS | Custom application styling |

---

## 3. Implemented Agent Tools

The agent currently supports five tools.

| Tool | Type | Description |
|---|---|---|
| `get_air_quality` | API | Retrieves air quality information, including US AQI and PM2.5. |
| `get_activity_advice` | Local Python | Provides activity-specific recommendations based on AQI. |
| `get_earthquake_watch` | API | Retrieves nearby earthquake events and calculates their distances. |
| `get_flood_risk` | API | Estimates river flood risk using current and historical discharge data. |
| `get_golden_hour` | API | Retrieves sunrise, sunset, golden-hour timings, and cloud-cover forecasts. |

### API Tools vs. Local Python Tools

**API tools** retrieve information from external services:

- `get_air_quality`
- `get_earthquake_watch`
- `get_flood_risk`
- `get_golden_hour`

**Local Python tool:**

- `get_activity_advice`

The activity advice tool uses deterministic Python logic rather than an external API. This makes the AQI-based recommendation calculation predictable and easy to test.

The earthquake distance calculation also uses a local Python implementation of the Haversine formula.

---

## 4. Agent Architecture

The application follows a tool-calling agent architecture.

```text
                User Question
                     |
                     v
                Streamlit UI
                     |
                     v
                  Groq LLM
                     |
                     v
           Tool Selection / Reasoning
                     |
           +---------+---------+
           |                   |
           v                   v
        API Tools          Local Tools
           |                   |
           v                   v
     External APIs       Python Functions
           |                   |
           +---------+---------+
                     |
                     v
                Tool Results
                     |
                     v
                  Groq LLM
                     |
                     v
                 Final Answer
                     |
                     v
                Streamlit UI
```

### Execution Flow

1. The user submits a natural-language question through Streamlit.
2. Groq analyzes the question and selects the required tool or tools.
3. LangChain executes the selected tools.
4. Tools return their results to the agent.
5. If necessary, the LLM requests another tool.
6. The LLM generates the final response using the available results.
7. Streamlit displays the answer and the tools executed.

The agent supports sequential tool execution when a question requires multiple operations.

For example, an outdoor cycling safety question can require:

1. `get_air_quality` to retrieve AQI and PM2.5.
2. `get_activity_advice` to generate cycling-specific advice.

---

## 5. Public APIs Used

All environmental data APIs used in this project are publicly accessible and do not require API keys.

Only Groq requires an API key.

### 5.1 Open-Meteo Geocoding API

**Purpose:** Converts a city name into geographic coordinates.

Base URL:

```text
https://geocoding-api.open-meteo.com/v1/search
```

Example request:

```text
https://geocoding-api.open-meteo.com/v1/search?name=Lahore&count=1
```

Parameters:

- `name`: City name.
- `count`: Number of matching locations.
- `language`: Response language.
- `format`: Response format.

The returned latitude and longitude are used by other environmental APIs.

### 5.2 Open-Meteo Air Quality API

**Purpose:** Retrieves air quality information.

Base URL:

```text
https://air-quality-api.open-meteo.com/v1/air-quality
```

Example request:

```text
https://air-quality-api.open-meteo.com/v1/air-quality?latitude=31.55&longitude=74.34&hourly=us_aqi,pm2_5&forecast_days=2
```

Parameters:

- `latitude`: Geographic latitude.
- `longitude`: Geographic longitude.
- `hourly`: Requested hourly variables.
- `forecast_days`: Number of forecast days.

Data used:

- US AQI.
- PM2.5 concentration.

### 5.3 Open-Meteo Flood API

**Purpose:** Retrieves river discharge and historical discharge information for flood-risk estimation.

Base URL:

```text
https://flood-api.open-meteo.com/v1/flood
```

Example request:

```text
https://flood-api.open-meteo.com/v1/flood?latitude=27.7&longitude=68.86&daily=river_discharge,river_discharge_mean&past_days=30&forecast_days=14
```

Parameters:

- `latitude`: Geographic latitude.
- `longitude`: Geographic longitude.
- `daily`: Requested river discharge variables.
- `past_days`: Historical data period.
- `forecast_days`: Forecast period.

Data used:

- River discharge.
- Mean river discharge.

**Important:** Flood-risk categories are educational heuristics, not official flood warnings. The nearest model grid cell may not represent the actual condition of a nearby river.

### 5.4 Open-Meteo Forecast API

**Purpose:** Retrieves hourly cloud-cover forecasts for photography planning.

Base URL:

```text
https://api.open-meteo.com/v1/forecast
```

Example request:

```text
https://api.open-meteo.com/v1/forecast?latitude=31.55&longitude=74.34&hourly=cloud_cover&forecast_days=2
```

Parameters:

- `latitude`: Geographic latitude.
- `longitude`: Geographic longitude.
- `hourly`: Requested weather variables.
- `forecast_days`: Forecast period.

Data used:

- Hourly cloud cover.

### 5.5 USGS Earthquake API

**Purpose:** Retrieves earthquake events around a specified geographic location.

Base URL:

```text
https://earthquake.usgs.gov/fdsnws/event/1/query
```

Example request:

```text
https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&latitude=33.7&longitude=73.0&maxradiuskm=300&minmagnitude=3
```

Parameters:

- `format`: Response format, GeoJSON.
- `latitude`: Search-center latitude.
- `longitude`: Search-center longitude.
- `maxradiuskm`: Maximum search radius.
- `minmagnitude`: Minimum earthquake magnitude.

Data used:

- Magnitude.
- Location.
- Event time.
- Epicenter coordinates.
- Depth.
- Event URL.

The Haversine formula is implemented in Python to calculate the distance between the selected city and earthquake epicenters.

### 5.6 Sunrise-Sunset API

**Purpose:** Retrieves sunrise, sunset, and golden-hour timings.

Base URL:

```text
https://api.sunrise-sunset.org/v2
```

Example request:

```text
https://api.sunrise-sunset.org/v2?lat=31.55&lng=74.34
```

Parameters:

- `lat`: Latitude.
- `lng`: Longitude.
- `date`: Requested date.

Data used:

- Sunrise.
- Sunset.
- Morning golden hour.
- Evening golden hour.
- Timezone information.

**Attribution:** Sun data by Sunrise-Sunset.org.

---

## 6. Environment Variables and Configuration

The application uses a `.env` file to store configuration values.

Create a file named `.env` in the project root directory.

### Example `.env` File

```env
# =================================
# GROQ CONFIGURATION
# =================================

GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b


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
| `GROQ_API_KEY` | API key required to access Groq. |
| `GROQ_MODEL` | Groq model used by the application. |
| `OPEN_METEO_GEOCODING_URL` | Open-Meteo Geocoding endpoint. |
| `OPEN_METEO_AIR_QUALITY_URL` | Open-Meteo Air Quality endpoint. |
| `OPEN_METEO_FLOOD_URL` | Open-Meteo Flood endpoint. |
| `OPEN_METEO_FORECAST_URL` | Open-Meteo Forecast endpoint. |
| `USGS_EARTHQUAKE_URL` | USGS Earthquake endpoint. |
| `SUNRISE_SUNSET_URL` | Sunrise-Sunset endpoint. |
| `TIMEOUT` | Maximum HTTP request timeout in seconds. |

### Important Configuration Notes

- Groq requires an API key.
- Open-Meteo, USGS, and Sunrise-Sunset endpoints are used without API keys.
- Store the actual API key only in your local `.env` file.
- Query parameters are generated dynamically by the Python application.
- The `.env` file must not be committed to GitHub.

Get a Groq API key:

https://console.groq.com/keys

---

## 7. Project Structure

```text
Environmental_Intelligence_Agent/
│
├── assets/
│   └── Smart Forest Monitoring_ Connecting Nature, Data, and Technology.jpg
│       └── Application background image.
│
├── styles/
│   └── main.css
│       └── Custom Streamlit styling.
│
├── app.py
│   └── Streamlit user interface, session management,
│       background loading, and agent interaction.
│
├── my_agent.py
│   └── API functions, Python tools, system prompt,
│       agent creation, and ask() function.
│
├── run_live.py
│   └── Runs the agent using the real LLM.
│
├── live_llm.py
│   └── Groq model configuration.
│
├── check_env.py
│   └── Checks environment configuration.
│
├── test_groq.py
│   └── Optional Groq connection test.
│
├── test_groq_agent.py
│   └── Optional live agent and tool-calling test.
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
├── requirements.txt
│   └── Python dependencies.
│
├── pytest.ini
│   └── Pytest configuration.
│
├── pytest_output.txt
│   └── Saved automated test results.
│
├── report.md
│   └── Assignment report and reflection answers.
│
├── README.md
│   └── Project documentation.
│
├── .env
│   └── Private environment configuration.
│
├── .gitignore
│   └── Excludes environment files and generated caches.
│
└── .streamlit/
    └── secrets.toml (optional local Streamlit secrets)
```

The `.env` and `.streamlit/secrets.toml` files are private configuration files. They should not be committed to GitHub.

---

## 8. Installation and Setup

### Prerequisites

- Python 3.10 or newer.
- Internet connection.
- Groq API key.

### Step 1: Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
cd Environmental_Intelligence_Agent
```

Alternatively, download and extract the project ZIP.

### Step 2: Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv venv
```

### Step 3: Activate the Virtual Environment

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, temporarily allow activation for the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate again:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The project uses LangChain Groq and Streamlit in addition to the original backend dependencies.

### Step 5: Configure Environment Variables

Create `.env` in the project root and add the configuration from Section 6.

Replace:

```env
GROQ_API_KEY=your_groq_api_key
```

with your actual Groq API key.

### Step 6: Verify Configuration

Run:

```powershell
python check_env.py
```

This checks whether the environment configuration can be loaded.

### Step 7: Verify Groq Connection

If `test_groq.py` is present, run:

```powershell
python test_groq.py
```

This checks basic model connectivity.

For a live agent and tool-calling test, run:

```powershell
python test_groq_agent.py
```

This verifies whether the model can interact with the LangChain agent and its tools.

---

## 9. Running the Application

### Option 1: Run the Streamlit Web Interface

Start the application using:

```powershell
streamlit run app.py
```

Streamlit will open the application in your browser.

The interface provides:

- Environmental Intelligence Agent title.
- Developer credit: Abdul Samad Afridi.
- Interactive chat input.
- Assistant and user messages.
- Display of executed tools.
- Forest-monitoring background image.
- Custom sidebar styling.
- Three-question session limit.

### Option 2: Run the Agent from the Terminal

To run the command-line version:

```powershell
python run_live.py
```

The application will:

1. Load environment variables.
2. Initialize the Groq model.
3. Create the LangChain agent.
4. Submit predefined questions.
5. Allow the LLM to select appropriate tools.
6. Execute API and local Python tools.
7. Display tool calls and final answers.

---

## 10. Streamlit Interface and Features

### 10.1 Custom Background

The application uses a forest-monitoring image as the background.

Image location:

```text
assets/Smart Forest Monitoring_ Connecting Nature, Data, and Technology.jpg
```

The background is applied to both the main application and sidebar using CSS.

### 10.2 External CSS

The application styling is maintained separately from Python code.

CSS file:

```text
styles/main.css
```

The `app.py` file loads this CSS and applies the background image.

This separation makes the interface easier to maintain and customize.

### 10.3 Three-Question Limit

For learning and testing purposes, the application allows a maximum of three questions per active Streamlit session.

The interface tracks:

- Questions submitted.
- Questions remaining.
- Whether the session limit has been reached.

After three questions, the chat input is disabled or hidden according to the application implementation.

**Important:** This is a session-based limit, not a permanent per-user quota. Starting a new session or refreshing in a way that creates a new session can reset the counter.

### 10.4 Conversation History

The application uses Streamlit session state to maintain conversation messages during the active session.

This allows users to see their previous questions and answers without losing the visible conversation after normal Streamlit reruns.

### 10.5 Executed Tools

The application displays which tools were called by the agent.

This is useful for understanding whether the LLM:

- Selected the correct tool.
- Called multiple tools when necessary.
- Used tool results to generate its response.

---

## 11. Testing Questions

Use these questions to test the main capabilities of the Environmental Intelligence Agent.

### Test 1: Air Quality Monitoring

```text
What is the current air quality in Lahore, Pakistan?
Include AQI, PM2.5, pollution category, and health implications.
```

Expected tool:

```text
get_air_quality
```

### Test 2: Earthquake Monitoring

```text
Show me recent earthquake activity near Islamabad, Pakistan.
Include earthquake magnitude, location, depth, and distance.
```

Expected tool:

```text
get_earthquake_watch
```

### Test 3: Flood Risk Assessment

```text
What is the estimated river flood risk near Lahore, Pakistan?
Explain the current river discharge compared with its historical average.
```

Expected tool:

```text
get_flood_risk
```

### Bonus Test: Outdoor Activity Advice

After resetting the question counter, try:

```text
Is it safe to go cycling outdoors in Lahore today?
Check air quality and provide activity-specific health advice.
```

Expected tools:

```text
get_air_quality
get_activity_advice
```

**Testing tip:** Check the executed-tools section after each question. This helps verify that the LLM actually called the Python tools instead of simply generating an answer.

---

## 12. Running Automated Tests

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

### Previously Recorded Test Result

```text
........... [100%]

11 passed
```

The tests use a fake LLM and mocked HTTP responses, so they do not require a live Groq request or internet access.

Run the tests again after making changes to verify the current project state.

---

## 13. Streamlit Deployment

The application can be deployed using Streamlit Community Cloud.

### Step 1: Push the Project to GitHub

Make sure the repository contains:

- `app.py`
- `my_agent.py`
- `live_llm.py`
- `styles/main.css`
- `assets/`
- `requirements.txt`
- Other required project files.

Do not upload `.env` or API keys.

### Step 2: Open Streamlit Community Cloud

https://share.streamlit.io/

Sign in using your GitHub account and create a new application.

Select:

- GitHub repository.
- Branch.
- Main application file: `app.py`.

### Step 3: Configure Secrets

In the Streamlit application settings, add the following secrets:

```toml
GROQ_API_KEY = "your_actual_groq_api_key"
GROQ_MODEL = "openai/gpt-oss-20b"
```

The application must read these values from Streamlit secrets or environment variables.

### Step 4: Deploy

Deploy the application and wait for the build to complete.

**Important deployment checks:**

- Ensure `requirements.txt` includes all required dependencies.
- Ensure the `assets` folder is committed to GitHub.
- Ensure `styles/main.css` is committed.
- Configure the Groq API key in Streamlit secrets.
- Never commit `.env` or `secrets.toml`.

---

## 14. Error Handling

The application includes error handling for common API problems, including:

- Invalid city names.
- Missing API results.
- Network connection failures.
- HTTP request errors.
- Missing response fields.
- Invalid input values.

API tools return error messages beginning with `Error` rather than allowing handled API failures to crash the agent.

The LLM receives these errors and can provide a user-friendly explanation.

---

## 15. Important Limitations

1. **Air Quality:** The current implementation selects the first returned hourly value. It should be aligned with the current local timestamp before being treated as a real-time observation.

2. **Flood Risk:** Flood categories use classroom-defined discharge ratios and are not official flood warnings.

3. **Earthquake Watch:** Results depend on the configured search radius and minimum magnitude.

4. **Golden Hour:** Cloud cover is forecast data and may not represent actual sky conditions during the golden-hour window.

5. **External APIs:** API availability, response formats, and data freshness depend on third-party services.

6. **LLM Responses:** The LLM may interpret tool results incorrectly. Important numerical values and recommendations should be checked against the returned tool data.

7. **Question Limit:** The three-question limit is session-based and is not an account-level usage restriction.

---

## 16. Security and Git Configuration

The `.gitignore` file should contain:

```gitignore
venv/
.env
__pycache__/
.pytest_cache/
*.pyc
.streamlit/secrets.toml
```

Do not upload:

- `.env`
- `.streamlit/secrets.toml`
- Groq API keys.
- Virtual environment folders.
- Python cache files.

**Important:** Adding `.env` to `.gitignore` does not automatically stop Git from tracking a file that was committed previously.

If `.env` was already tracked, remove it from Git tracking while keeping your local copy:

```powershell
git rm --cached .env
git add .gitignore
git commit -m "Stop tracking environment secrets"
git push origin main
```

If a real API key was previously pushed to GitHub, rotate or revoke that key.

---

## 17. Future Improvements

Potential improvements include:

- Aligning AQI readings with the current local time.
- Scoring cloud cover specifically during golden-hour windows.
- Adding more environmental data sources.
- Integrating official local weather and flood warnings.
- Adding historical environmental trend analysis.
- Improving tool validation and response schemas.
- Adding user authentication and persistent question limits.
- Improving the Streamlit dashboard with environmental visualizations.
- Adding interactive maps for environmental monitoring.

---

## 18. Conclusion

The Environmental Intelligence Agent demonstrates how Large Language Models, LangChain tool calling, public APIs, and deterministic Python functions can work together to build an intelligent environmental information system.

The project explores practical agentic AI concepts, including:

- Dynamic tool selection.
- Sequential tool execution.
- External API integration.
- Deterministic Python functions.
- Error handling.
- Offline automated testing.
- Interactive AI application development using Streamlit.

**Developed by Abdul Samad Afridi**  
**AI Engineering Training Project**
