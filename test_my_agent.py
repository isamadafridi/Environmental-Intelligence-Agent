"""YOUR tests for YOUR scenario (at least 3). Look at worked_example/test_trip_agent.py first.

Rules: no real internet. Use monkeypatch to replace requests.get with a fake that returns
JSON shaped exactly like the real API reply (open the API URL in your browser to copy it).
"""
import requests

import my_agent


class FakeResponse:
    def __init__(self, data, status=200):
        self.data, self.status = data, status

    def json(self):
        return self.data

    def raise_for_status(self):
        if self.status >= 400:
            raise requests.HTTPError(f"HTTP {self.status}")


def test_first_api_parses_reply(monkeypatch):
    # TODO: fake_get returns FakeResponse({...real-looking JSON...}); check fetch_first_api's result
    raise NotImplementedError


def test_first_api_bad_input(monkeypatch):
    # TODO: fake an "empty / not found" reply and check that ValueError is raised
    raise NotImplementedError


def test_local_tool(monkeypatch):
    # TODO: check your local tool gives the right answer for a case you worked out by hand
    raise NotImplementedError
