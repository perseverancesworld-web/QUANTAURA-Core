"""Conservative verification primitives for MCE research artifacts.

This module evaluates declared check outcomes. It does not independently prove
scientific claims; check execution and independent implementation are supplied
by separately governed adapters.
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from quantaura.mce.models import StrictRecord


class CheckConclusion(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    INCONCLUSIVE = "INCONCLUSIVE"


class VerificationConclusion(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    INCONCLUSIVE = "INCONCLUSIVE"


class VerificationCheck(StrictRecord):
    check_id: str = Field(default_factory=lambda: str(uuid4()))
    description: str = Field(min_length=1, max_length=1000)
    conclusion: CheckConclusion
    evidence_ref: str | None = None
    details: str = Field(default="", max_length=4000)


class VerificationReport(StrictRecord):
    report_id: str = Field(default_factory=lambda: str(uuid4()))
    subject_ref: str = Field(min_length=1)
    verifier_identity: str = Field(min_length=1)
    independent_implementation: bool = False
    checks: tuple[VerificationCheck, ...] = Field(min_length=1)
    counterexamples: tuple[str, ...] = ()
    limitations: tuple[str, ...] = ()
    conclusion: VerificationConclusion
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


def evaluate_verification(
    *,
    subject_ref: str,
    verifier_identity: str,
    checks: tuple[VerificationCheck, ...],
    independent_implementation: bool,
    counterexamples: tuple[str, ...] = (),
    limitations: tuple[str, ...] = (),
) -> VerificationReport:
    """Fail closed: failures dominate; uncertainty or non-independent checks cannot pass."""
    if any(check.conclusion is CheckConclusion.FAIL for check in checks):
        conclusion = VerificationConclusion.FAIL
    elif (
        not checks
        or not independent_implementation
        or any(check.conclusion is CheckConclusion.INCONCLUSIVE for check in checks)
    ):
        conclusion = VerificationConclusion.INCONCLUSIVE
    else:
        conclusion = VerificationConclusion.PASS

    return VerificationReport(
        subject_ref=subject_ref,
        verifier_identity=verifier_identity,
        independent_implementation=independent_implementation,
        checks=checks,
        counterexamples=counterexamples,
        limitations=limitations,
        conclusion=conclusion,
    )
