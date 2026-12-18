
import pytest

from my_agent import fetch_coordinates, activity_advice


class FakeResponse:
    def __init__(self, data):
        self.data = data

    def raise_for_status(self):
        pass

    def json(self):
        return self.data


def test_fetch_coordinates_parses_reply(monkeypatch):
    def fake_get(url, params, timeout):
        return FakeResponse({
            "results": [
                {
                    "name": "Lahore",
                    "latitude": 31.558,
                    "longitude": 74.35071,
                    "country": "Pakistan",
                    "admin1": "Punjab"
                }
            ]
        })

    monkeypatch.setattr("my_agent.requests.get", fake_get)

    result = fetch_coordinates("Lahore")

    assert len(result) == 1
    assert result[0]["name"] == "Lahore"
    assert result[0]["country"] == "Pakistan"


def test_fetch_coordinates_no_results(monkeypatch):
    def fake_get(url, params, timeout):
        return FakeResponse({"results": []})

    monkeypatch.setattr("my_agent.requests.get", fake_get)

    with pytest.raises(ValueError):
        fetch_coordinates("UnknownCity123")


def test_local_activity_advice():
    result = activity_advice(45, "walking")

    assert result["category"] == "Good"
    assert result["aqi"] == 45
    assert result["activity"] == "walking"
    assert "advice" in result
