import extractor
from app.main import app


def test_max_attempts_is_three():
    assert extractor.MAX_ATTEMPTS == 3