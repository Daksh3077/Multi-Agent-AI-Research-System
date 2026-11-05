import importlib.util
import json
from pathlib import Path
from unittest.mock import Mock

import httpx
import pytest


@pytest.fixture
def evaluator(tmp_path, monkeypatch):
    path = Path(__file__).resolve().parents[1] / "evaluation" / "run_live.py"
    spec = importlib.util.spec_from_file_location("live_evaluation", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "OUTPUT", tmp_path)
    return module


def test_frozen_reference_case_counts(evaluator):
    cases = evaluator.validate_cases(json.loads(evaluator.CASES.read_text()))
    assert len({case["source"] for case in cases}) == 10


def test_provider_error_saved_without_secret_details(evaluator, agents, monkeypatch):
    monkeypatch.setattr("dotenv.load_dotenv", lambda *a, **kw: None)
    request = httpx.Request("POST", "https://api.mistral.ai/v1/chat/completions")
    response = httpx.Response(429, request=request)
    agents.build_search_agent.return_value.invoke.side_effect = httpx.HTTPStatusError(
        "sensitive details", request=request, response=response,
    )
    result = evaluator.run_case({"id": "failure", "question": "test"}, "unused.env")
    assert result["http_status"] == 429
    assert not result["completed"]
    assert "sensitive details" not in json.dumps(result)


def test_rate_limit_stops_later_attempts(evaluator, monkeypatch):
    evaluator.RATE_LIMITED.set()
    launch = Mock()
    monkeypatch.setattr(evaluator.subprocess, "run", launch)
    evaluator.launch({"id": "never-started"}, "unused.env")
    launch.assert_not_called()
