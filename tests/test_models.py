import pytest
from pydantic import ValidationError

from app.models.ask import AskResponse, Citation


def test_high_confidence_requires_citation():
    with pytest.raises(ValidationError, match="must cite at least one source"):
        AskResponse(answer="Torque is 25 Nm", confidence="high")


def test_high_confidence_with_citation_is_valid():
    response = AskResponse(
        answer="Torque is 25 Nm",
        confidence="high",
        citations=[Citation(document="A320 AMM", page=112, snippet="Torque to 25 Nm")],
    )
    assert response.citations[0].page == 112
