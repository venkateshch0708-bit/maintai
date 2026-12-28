import pytest

from app.models.ask import AnswerStatus, Confidence
from app.models.llm import LLMAnswer


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "app": "MaintAI", "environment": "test"}


def test_ask_returns_structured_answer(client, fake_llm):
    fake_llm.next_output = LLMAnswer(
        status=AnswerStatus.ANSWERED,
        answer="The APU supplies electrical power and bleed air.",
        confidence=Confidence.MEDIUM,
        manual_reference=None,
    )
    response = client.post(
        "/ask", json={"question": "What does the APU do?", "aircraft_type": "A320"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "answered"
    assert body["answer"] == "The APU supplies electrical power and bleed air."
    assert body["confidence"] == "medium"
    assert body["usage"] == {
        "model": "fake-model",
        "prompt_version": "ask-v3",
        "input_tokens": 10,
        "output_tokens": 5,
    }
    assert "<question>What does the APU do?</question>" in fake_llm.last_user


def test_high_confidence_is_capped_without_citations(client, fake_llm):
    fake_llm.next_output = LLMAnswer(
        status=AnswerStatus.ANSWERED,
        answer="The APU is in the tail.",
        confidence=Confidence.HIGH,
        manual_reference=None,
    )
    body = client.post("/ask", json={"question": "Where is the APU?"}).json()
    assert body["confidence"] == "medium"


def test_needs_manual_passes_reference_through(client, fake_llm):
    fake_llm.next_output = LLMAnswer(
        status=AnswerStatus.NEEDS_MANUAL,
        answer="Check the approved manual for that torque.",
        confidence=Confidence.HIGH,
        manual_reference="A320 AMM",
    )
    body = client.post(
        "/ask", json={"question": "What is the fuel pump fitting torque?"}
    ).json()
    assert body["status"] == "needs_manual"
    assert body["manual_reference"] == "A320 AMM"


@pytest.mark.parametrize(
    ("payload", "error_type"),
    [
        ({"question": "hi"}, "string_too_short"),
        ({"question": "?????"}, "value_error"),
        (
            {"question": "Where is the fuel filter?", "max_sources": 50},
            "less_than_equal",
        ),
        ({"question": "Where is the fuel filter?", "colour": "red"}, "extra_forbidden"),
        ({}, "missing"),
    ],
)
def test_ask_rejects_bad_input(client, payload, error_type):
    response = client.post("/ask", json=payload)
    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == error_type
