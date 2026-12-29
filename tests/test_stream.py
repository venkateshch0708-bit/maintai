import json


def parse_sse(text: str) -> list[tuple[str, dict]]:
    events = []
    for block in text.strip().split("\n\n"):
        event_line, data_line = block.split("\n")
        events.append(
            (
                event_line.removeprefix("event: "),
                json.loads(data_line.removeprefix("data: ")),
            )
        )
    return events


def test_stream_sends_deltas_then_done(client):
    response = client.post("/ask/stream", json={"question": "What does the APU do?"})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    events = parse_sse(response.text)
    assert [name for name, _ in events] == ["delta", "delta", "done"]
    assert (
        "".join(data["text"] for name, data in events if name == "delta")
        == "The APU supplies power."
    )
    assert events[-1][1]["usage"]["prompt_version"] == "ask-stream-v1"


def test_stream_failure_becomes_error_event(client, fake_llm):
    fake_llm.stream_error = RuntimeError("provider connection dropped")
    response = client.post("/ask/stream", json={"question": "What does the APU do?"})
    assert response.status_code == 200
    events = parse_sse(response.text)
    assert [name for name, _ in events] == ["delta", "delta", "error"]


def test_stream_still_validates_input(client):
    response = client.post("/ask/stream", json={"question": "hi"})
    assert response.status_code == 422
