"""extract()'s retry path, with a FAKE LLM"""

import json
from unittest.mock import Mock

import pytest
from google.genai import errors

import extractor

GOOD_JSON = json.dumps({
    "is_job_posting": True,
    "company": "Acme",
    "role": "Backend Intern",
    "location": "Delhi",
    "is_remote": False,
    "stipend_per_month": 20000,
    "skills": ["Python"],
})
BAD_JSON = "not json"


def api_error(cls, code: int):
    """Build a real google-genai error, e.g. api_error(errors.ClientError, 429)."""
    return cls(code, {"error": {"code": code, "message": "fake", "status": "FAKE"}})


@pytest.fixture
def fake_llm(monkeypatch):
    """Replace extractor.call_llm with a Mock. Each test sets fake_llm.side_effect."""
    fake = Mock()
    monkeypatch.setattr(extractor, "call_llm", fake)
    return fake


@pytest.fixture
def fake_sleep(monkeypatch):
    """Replace time.sleep (as extractor sees it) with a Mock: no real waiting,
    and we can check HOW LONG extract tried to wait."""
    wait = Mock()
    monkeypatch.setattr(extractor.time, "sleep", wait)
    return wait


def run_extract():
    """Call extract like main() does. client=None is fine: the real call_llm
    (the only thing that touches the client) is replaced."""
    return extractor.extract(client=None, model="fake-model",
                             posting_text="Acme is hiring a backend intern")


def test_good_first_reply_needs_one_call(fake_llm, fake_sleep):
    fake_llm.side_effect = [GOOD_JSON]
    result = run_extract()
    assert result.company == "Acme"
    assert fake_llm.call_count == 1
    fake_sleep.assert_not_called()


def test_bad_json_then_good_retries_once(fake_llm, fake_sleep):
    fake_llm.side_effect = [BAD_JSON, GOOD_JSON]
    result = run_extract()
    assert result.company == "Acme"
    assert fake_llm.call_count == 2
    fake_sleep.assert_not_called()


def test_retry_sends_the_validation_error_back(fake_llm, fake_sleep):
    fake_llm.side_effect = [BAD_JSON, GOOD_JSON]
    run_extract()
    second_contents = fake_llm.call_args_list[1].args[2]
    assert len(second_contents) == 3
    assert second_contents[1].parts[0].text == BAD_JSON
    assert "failed Validation" in second_contents[2].parts[0].text


def test_gives_up_after_max_attempts(fake_llm, fake_sleep):
    fake_llm.side_effect = [BAD_JSON] * (extractor.MAX_ATTEMPTS + 2)
    result = run_extract()
    assert result is None
    assert fake_llm.call_count == extractor.MAX_ATTEMPTS


def test_rate_limit_waits_then_retries(fake_llm, fake_sleep):
    fake_llm.side_effect = [api_error(errors.ClientError, 429), GOOD_JSON]
    result = run_extract()
    assert result is not None
    assert fake_llm.call_count == 2
    fake_sleep.assert_called_once_with(1)


def test_server_errors_back_off_exponentially(fake_llm, fake_sleep):
    fake_llm.side_effect = [api_error(errors.ServerError, 503)] * (extractor.MAX_ATTEMPTS)
    result = run_extract()
    assert result is None
    waits = [c.args[0] for c in fake_sleep.call_args_list]
    assert waits == [1, 2]


def test_client_error_400_is_not_retried(fake_llm, fake_sleep):
    fake_llm.side_effect = [api_error(errors.ClientError, 400), GOOD_JSON]
    result = run_extract()
    assert result is None
    assert fake_llm.call_count == 1
    fake_sleep.assert_not_called()


def test_empty_model_reply_does_not_crash_extract(fake_llm, fake_sleep):
    fake_llm.side_effect = [RuntimeError("Gemini returned no text"), GOOD_JSON]
    result = run_extract()
    assert result is None
    assert fake_llm.call_count == 1
