"""Strict, versioned data contracts for the MCE knowledge graph."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator


SCHEMA_VERSION = "mce.knowledge.v0.1"


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class NodeType(str, Enum):
    CONCEPT = "CONCEPT"
    EQUATION = "EQUATION"
    THEORY = "THEORY"
    OBSERVATION = "OBSERVATION"
    EXPERIMENT = "EXPERIMENT"
    DATASET = "DATASET"
    CODE = "CODE"
    MATERIAL = "MATERIAL"
    PERSON_OR_ORG = "PERSON_OR_ORG"


class RelationType(str, Enum):
    SUPPORTS = "SUPPORTS"
    CONTRADICTS = "CONTRADICTS"
    DERIVED_FROM = "DERIVED_FROM"
    IMPLEMENTS = "IMPLEMENTS"
    MEASURES = "MEASURES"
    ANALOGOUS_TO = "ANALOGOUS_TO"
    DEPENDS_ON = "DEPENDS_ON"
    TESTS = "TESTS"
    SUPERSEDES = "SUPERSEDES"


class StrictRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, validate_assignment=True)


class KnowledgeNode(StrictRecord):
    node_id: str = Field(default_factory=lambda: str(uuid4()))
    schema_version: str = SCHEMA_VERSION
    node_type: NodeType
    canonical_label: str = Field(min_length=1, max_length=240)
    description: str = Field(default="", max_length=12000)
    domain_tags: tuple[str, ...] = ()
    claims: tuple[str, ...] = ()
    provenance: tuple[str, ...] = ()
    lifecycle_state: str = Field(default="CANDIDATE", min_length=1, max_length=40)
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)

    @field_validator("canonical_label")
    @classmethod
    def label_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("canonical_label must not be blank")
        return value.strip()

    @field_validator("created_at", "updated_at")
    @classmethod
    def timestamps_must_be_timezone_aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("timestamps must be timezone-aware")
        return value.astimezone(timezone.utc)


class KnowledgeEdge(StrictRecord):
    edge_id: str = Field(default_factory=lambda: str(uuid4()))
    schema_version: str = SCHEMA_VERSION
    source_node_id: str = Field(min_length=1)
    target_node_id: str = Field(min_length=1)
    relation_type: RelationType
    rationale: str = Field(default="", max_length=12000)
    evidence_refs: tuple[str, ...] = ()
    confidence: float | None = Field(default=None, ge=0.0, le=1.0)
    provenance: tuple[str, ...] = ()
    created_at: datetime = Field(default_factory=utc_now)

    @field_validator("created_at")
    @classmethod
    def timestamp_must_be_timezone_aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("created_at must be timezone-aware")
        return value.astimezone(timezone.utc)


def canonical_json(record: BaseModel) -> str:
    """Stable JSON representation used for storage and integrity hashing."""
    import json

    return json.dumps(
        record.model_dump(mode="json"),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )


class HypothesisStatus(str, Enum):
    CANDIDATE = "CANDIDATE"
    FORMALIZED = "FORMALIZED"
    TESTABLE = "TESTABLE"
    EXPERIMENTAL = "EXPERIMENTAL"
    VALIDATED = "VALIDATED"
    REJECTED = "REJECTED"
    DEFERRED = "DEFERRED"
    RETIRED = "RETIRED"


class Prediction(StrictRecord):
    observable: str = Field(min_length=1, max_length=500)
    expected_result: str = Field(min_length=1, max_length=2000)
    boundary_conditions: tuple[str, ...] = ()
    procedure: str = Field(min_length=1, max_length=4000)


class Falsifier(StrictRecord):
    observation: str = Field(min_length=1, max_length=2000)
    interpretation: str = Field(min_length=1, max_length=2000)


class Hypothesis(StrictRecord):
    hypothesis_id: str = Field(default_factory=lambda: str(uuid4()))
    schema_version: str = "mce.hypothesis.v0.1"
    question: str = Field(min_length=1, max_length=2000)
    claim: str = Field(min_length=1, max_length=4000)
    scope_and_domain: str = Field(min_length=1, max_length=2000)
    assumptions: tuple[str, ...] = ()
    candidate_explanations: tuple[str, ...] = ()
    predictions: tuple[Prediction, ...] = Field(min_length=1)
    falsifiers: tuple[Falsifier, ...] = Field(min_length=1)
    confounders: tuple[str, ...] = ()
    prior_evidence_refs: tuple[str, ...] = ()
    status: HypothesisStatus = HypothesisStatus.CANDIDATE
    authoring_agent: str = Field(min_length=1, max_length=200)
    reviewer_id: str | None = None
    created_at: datetime = Field(default_factory=utc_now)

    @field_validator("created_at")
    @classmethod
    def created_at_must_be_timezone_aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("created_at must be timezone-aware")
        return value.astimezone(timezone.utc)
