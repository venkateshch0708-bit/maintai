from app.models.ask import Confidence


def cap_confidence(confidence: Confidence, has_citations: bool) -> Confidence:
    """An answer without sources can never be high confidence, whatever the model says."""
    if confidence is Confidence.HIGH and not has_citations:
        return Confidence.MEDIUM
    return confidence
