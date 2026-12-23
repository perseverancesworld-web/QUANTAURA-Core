"""Deterministic hypothesis formalization and lifecycle guardrails."""

from __future__ import annotations

from dataclasses import dataclass

from quantaura.mce.models import Hypothesis, HypothesisStatus


@dataclass(frozen=True)
class HypothesisAssessment:
    hypothesis_id: str
    testable: bool
    blockers: tuple[str, ...]


def assess_hypothesis(hypothesis: Hypothesis) -> HypothesisAssessment:
    """Assess structure, not truth. A structurally testable claim may still be false."""
    blockers: list[str] = []
    if not hypothesis.predictions:
        blockers.append("at least one prediction is required")
    if not hypothesis.falsifiers:
        blockers.append("at least one explicit falsifier is required")
    if any(not item.boundary_conditions for item in hypothesis.predictions):
        blockers.append("each prediction must declare boundary conditions")
    if not hypothesis.prior_evidence_refs:
        blockers.append("no prior evidence is linked; record this limitation")
    return HypothesisAssessment(
        hypothesis_id=hypothesis.hypothesis_id,
        testable=not blockers,
        blockers=tuple(blockers),
    )


def mark_testable(hypothesis: Hypothesis) -> Hypothesis:
    """Return a new TESTABLE record only when required structure is present."""
    assessment = assess_hypothesis(hypothesis)
    if not assessment.testable:
        raise ValueError("; ".join(assessment.blockers))
    return hypothesis.model_copy(update={"status": HypothesisStatus.TESTABLE})
