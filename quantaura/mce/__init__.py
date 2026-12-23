"""Missing Connections Engine: governed research primitives.

MCE proposes and organizes research. It is not an execution authority.
"""

from quantaura.mce.hypothesis import HypothesisAssessment, assess_hypothesis, mark_testable
from quantaura.mce.models import (
    Falsifier,
    Hypothesis,
    HypothesisStatus,
    KnowledgeEdge,
    KnowledgeNode,
    NodeType,
    Prediction,
    RelationType,
)
from quantaura.mce.store import KnowledgeGraphStore
from quantaura.mce.verifier import (
    CheckConclusion,
    VerificationCheck,
    VerificationConclusion,
    VerificationReport,
    evaluate_verification,
)

__all__ = [
    "CheckConclusion",
    "Falsifier",
    "Hypothesis",
    "HypothesisAssessment",
    "HypothesisStatus",
    "KnowledgeEdge",
    "KnowledgeGraphStore",
    "KnowledgeNode",
    "NodeType",
    "Prediction",
    "RelationType",
    "VerificationCheck",
    "VerificationConclusion",
    "VerificationReport",
    "assess_hypothesis",
    "evaluate_verification",
    "mark_testable",
]
