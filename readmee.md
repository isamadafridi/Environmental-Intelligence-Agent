# Environmental Intelligence Agent

## 1. Project Overview

The Environmental Intelligence Agent is a tool-calling AI assistant developed using LangChain and Google's Gemini model.

It provides environmental information using external APIs and local Python functions. The agent can retrieve air quality, earthquake activity, river flood estimates, and golden-hour timings for different cities.

## 2. Technologies Used

- Python 3.10+
- LangChain
- Google Gemini 2.5 Flash
- Open-Meteo APIs
- USGS Earthquake API
- Sunrise-Sunset API
- Requests
- Pytest

## 3. Implemented Tools

| Tool | Description |
|---|---|
| get_air_quality | Retrieves air quality information for a city. |
| get_activity_advice | Provides outdoor activity recommendations based on AQI. |
| get_earthquake_watch | Retrieves nearby earthquake events and calculates distances. |
| get_flood_risk | Estimates river flood risk using discharge data. |
| get_golden_hour | Retrieves sunrise, sunset, golden-hour timings, and cloud-cover forecasts. |

## 4. Agent Architecture

The user submits a natural-language question.

Gemini determines which tool or tools are required. LangChain executes the selected tools, returns their results to the model, and generates the final response.

The architecture includes:
- External API tools
- Local Python tools
- LLM-based tool selection
- Sequential tool execution
- Error handling

## 5. Testing

Automated tests were executed using Pytest.

Command:

```bash
python -m pytest -q
```

Result:

```text
11 passed
```

Custom tests use monkeypatch to simulate API responses without requiring an internet connection.

## 6. Limitations

- API results depend on external service availability.
- Environmental forecasts are estimates, not official emergency warnings.
- Flood risk thresholds are educational heuristics.
- Earthquake results depend on the selected search radius and minimum magnitude.
- Golden-hour photography scores are heuristic estimates.

## 7. Conclusion

This project demonstrates how LangChain tool calling can combine LLM reasoning, external APIs, and deterministic Python functions to build an environmental intelligence assistant.