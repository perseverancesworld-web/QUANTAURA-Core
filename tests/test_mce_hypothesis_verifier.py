import pytest
from pydantic import ValidationError

from quantaura.mce.hypothesis import assess_hypothesis, mark_testable
from quantaura.mce.models import (
    Falsifier,
    Hypothesis,
    HypothesisStatus,
    Prediction,
)
from quantaura.mce.verifier import (
    CheckConclusion,
    VerificationCheck,
    VerificationConclusion,
    evaluate_verification,
)


def valid_hypothesis(**overrides):
    values = dict(
        question="Does parameter x change observable y?",
        claim="Within the declared domain, increasing x increases y.",
        scope_and_domain="Toy deterministic model only.",
        assumptions=("Other parameters remain fixed.",),
        predictions=(
            Prediction(
                observable="y",
                expected_result="y increases as x increases",
                boundary_conditions=("x in [0, 1]",),
                procedure="Run the model at x=0.2 and x=0.8.",
            ),
        ),
        falsifiers=(
            Falsifier(
                observation="y is unchanged or decreases",
                interpretation="The directional claim is not supported.",
            ),
        ),
        prior_evidence_refs=("fixture:baseline",),
        authoring_agent="test-suite",
    )
    values.update(overrides)
    return Hypothesis(**values)


def test_hypothesis_requires_prediction_and_falsifier():
    with pytest.raises(ValidationError):
        valid_hypothesis(predictions=())
    with pytest.raises(ValidationError):
        valid_hypothesis(falsifiers=())


def test_hypothesis_assessment_requires_boundary_conditions_and_evidence():
    hypothesis = valid_hypothesis(
        predictions=(
            Prediction(
                observable="y",
                expected_result="increases",
                procedure="Compare two fixed inputs.",
            ),
        ),
        prior_evidence_refs=(),
    )
    result = assess_hypothesis(hypothesis)
    assert result.testable is False
    assert len(result.blockers) == 2


def test_mark_testable_changes_only_lifecycle_status():
    hypothesis = valid_hypothesis()
    result = mark_testable(hypothesis)
    assert result.status is HypothesisStatus.TESTABLE
    assert result.claim == hypothesis.claim
    assert hypothesis.status is HypothesisStatus.CANDIDATE


def test_verifier_fails_closed_without_independent_implementation():
    check = VerificationCheck(
        description="Deterministic baseline comparison",
        conclusion=CheckConclusion.PASS,
        evidence_ref="fixture:result",
    )
    report = evaluate_verification(
        subject_ref="hypothesis:test",
        verifier_identity="baseline-verifier",
        checks=(check,),
        independent_implementation=False,
    )
    assert report.conclusion is VerificationConclusion.INCONCLUSIVE


def test_verifier_reports_failure_even_if_other_checks_pass():
    checks = (
        VerificationCheck(description="check one", conclusion=CheckConclusion.PASS),
        VerificationCheck(description="check two", conclusion=CheckConclusion.FAIL),
    )
    report = evaluate_verification(
        subject_ref="hypothesis:test",
        verifier_identity="independent-reviewer",
        checks=checks,
        independent_implementation=True,
    )
    assert report.conclusion is VerificationConclusion.FAIL


def test_verifier_passes_only_when_all_checks_pass_independently():
    check = VerificationCheck(
        description="Independent implementation agrees",
        conclusion=CheckConclusion.PASS,
    )
    report = evaluate_verification(
        subject_ref="hypothesis:test",
        verifier_identity="independent-reviewer",
        checks=(check,),
        independent_implementation=True,
    )
    assert report.conclusion is VerificationConclusion.PASS

def test_verifier_returns_inconclusive_when_no_checks_exist():
    report = evaluate_verification(
        subject_ref="hypothesis:test",
        verifier_identity="baseline-verifier",
        checks=(),
        independent_implementation=True,
    )
    assert report.conclusion is VerificationConclusion.INCONCLUSIVE
