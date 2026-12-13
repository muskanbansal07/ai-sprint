import pytest

from app.memory import SessionStore


@pytest.fixture
def store():
    return SessionStore(max_turns=2)


def texts(history) -> list[str]:
    return [item.parts[0].text for item in history]


def test_new_session_is_empty(store):
    assert store.get("nobody") == []


def test_add_exchange_stores_user_then_model(store):
    store.add_exchange("a", "u1", "m1")
    history = store.get("a")
    assert texts(history) == ["u1", "m1"]
    assert [message.role for message in history] == ["user", "model"]

def test_sessions_are_isolated(store):
    store.add_exchange("a", "u1", "m1")
    history = store.get("a")
    assert texts(history) == ["u1", "m1"]

    history = store.get("b")
    assert texts(history) == []

def test_get_returns_a_copy(store):
    store.add_exchange("a", "hi", "hello")
    session = store.get("a")
    session.clear()
    history = store.get("a")
    assert texts(history) == ["hi", "hello"]

def test_exactly_max_turns_keeps_everything(store):
    store.add_exchange("a", "u1", "m1")
    store.add_exchange("a", "u2", "m2")
    history = store.get("a")
    assert texts(history) == ["u1", "m1", "u2", "m2"]

def test_over_max_turns_drops_oldest_exchange(store):
    store.add_exchange("a", "u1", "m1")
    store.add_exchange("a", "u2", "m2")
    store.add_exchange("a", "u3", "m3")
    history = store.get("a")
    assert texts(history) == ["u2", "m2", "u3", "m3"]

def test_reset_clears_history_and_returns_true(store):
    store.add_exchange("a", "u1", "m1")
    was_reset = store.reset("a")
    assert was_reset is True
    assert texts(store.get("a")) == []

def test_reset_unknown_session_returns_false(store):
    was_reset = store.reset("a")
    assert was_reset is False

@pytest.mark.parametrize(
    "bad",
    [
        0,  #just below boundary
        -1, #negative number
    ]
)

def test_invalid_max_turns_is_rejected(bad):
    with pytest.raises(ValueError, match="max_turns"):
        SessionStore(max_turns=bad)

def test_max_turns_one_is_allowed():
    store = SessionStore(max_turns=1)
    store.add_exchange("a", "u1", "m1")
    store.add_exchange("a", "u2", "m2")
    assert texts(store.get("a")) == ["u2", "m2"]





