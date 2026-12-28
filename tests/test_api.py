import pytest


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "app": "MaintAI", "environment": "test"}


def test_ask_valid_request(client):
    response = client.post(
        "/ask", json={"question": "What is the torque for the fuel pump fitting?"}
    )
    assert response.status_code == 200
    body = response.json()
    assert (
        "<question>What is the torque for the fuel pump fitting?</question>"
        in body["answer"]
    )
    assert body["confidence"] == "low"
    assert body["usage"] == {
        "model": "fake-model",
        "prompt_version": "ask-v2",
        "input_tokens": 10,
        "output_tokens": 5,
    }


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
