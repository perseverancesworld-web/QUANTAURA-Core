import pytest
from pydantic import ValidationError

from quantaura.g6_autonomy import (
    DIRECTIVES,
    DirectiveId,
    DirectiveProgress,
    DirectiveStatus,
    get_directive,
)


def test_registry_contains_all_twelve_unique_directives():
    assert len(DIRECTIVES) == 12
    assert len({item.directive_id for item in DIRECTIVES}) == 12
    assert {item.directive_id for item in DIRECTIVES} == set(DirectiveId)


def test_each_directive_has_objective_and_acceptance_criteria():
    for item in DIRECTIVES:
        assert len(item.objective) >= 10
        assert item.capabilities
        assert item.acceptance_criteria


def test_get_directive_accepts_stable_id():
    assert get_directive("G6-01").title == "Sovereign Reasoning"


def test_unknown_directive_is_rejected():
    with pytest.raises(ValueError):
        get_directive("G6-99")


def test_implemented_status_requires_evidence():
    with pytest.raises(ValidationError):
        DirectiveProgress(
            directive_id=DirectiveId.SOVEREIGN_REASONING,
            status=DirectiveStatus.IMPLEMENTED,
        )


def test_verified_status_requires_independent_verification():
    with pytest.raises(ValidationError):
        DirectiveProgress(
            directive_id=DirectiveId.SOVEREIGN_REASONING,
            status=DirectiveStatus.VERIFIED,
            evidence_refs=("commit:abc123",),
        )


def test_verified_status_accepts_both_evidence_and_independent_review():
    record = DirectiveProgress(
        directive_id=DirectiveId.SOVEREIGN_REASONING,
        status=DirectiveStatus.VERIFIED,
        evidence_refs=("commit:abc123", "test:unit-suite"),
        independent_verification_ref="review:independent-001",
    )
    assert record.status == DirectiveStatus.VERIFIED
