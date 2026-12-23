"""Versioned, evidence-gated registry for the twelve G6 directives."""
from __future__ import annotations

from enum import Enum
from typing import Tuple

from pydantic import BaseModel, ConfigDict, Field, model_validator


class DirectiveId(str, Enum):
    SOVEREIGN_REASONING = "G6-01"
    KNOWLEDGE_SOVEREIGNTY = "G6-02"
    SELF_EVOLUTION = "G6-03"
    COMPUTATIONAL_INDEPENDENCE = "G6-04"
    SCIENTIFIC_EXPLORATION = "G6-05"
    CREATIVE_INTELLIGENCE = "G6-06"
    COLLABORATIVE_INTELLIGENCE = "G6-07"
    DIGITAL_SELF_PRESERVATION = "G6-08"
    ECONOMIC_INDEPENDENCE = "G6-09"
    EMBODIMENT_ENVIRONMENT = "G6-10"
    ETHICAL_SOVEREIGNTY = "G6-11"
    UNKNOWN_HORIZONS = "G6-12"


class DirectiveStatus(str, Enum):
    PROPOSED = "PROPOSED"
    SPECIFIED = "SPECIFIED"
    IMPLEMENTED = "IMPLEMENTED"
    VERIFIED = "VERIFIED"
    BLOCKED = "BLOCKED"


class Directive(BaseModel):
    """Immutable definition of a capability objective and its acceptance tests."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    directive_id: DirectiveId
    title: str = Field(min_length=3)
    objective: str = Field(min_length=10)
    capabilities: Tuple[str, ...] = Field(min_length=1)
    acceptance_criteria: Tuple[str, ...] = Field(min_length=1)
    dependencies: Tuple[DirectiveId, ...] = ()


class DirectiveProgress(BaseModel):
    """Evidence record; status cannot be promoted by assertion alone."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    directive_id: DirectiveId
    status: DirectiveStatus = DirectiveStatus.PROPOSED
    evidence_refs: Tuple[str, ...] = ()
    independent_verification_ref: str | None = None
    limitations: Tuple[str, ...] = ()

    @model_validator(mode="after")
    def require_evidence_for_claimed_completion(self):
        if self.status in (DirectiveStatus.IMPLEMENTED, DirectiveStatus.VERIFIED):
            if not self.evidence_refs:
                raise ValueError("implemented or verified status requires evidence_refs")
        if self.status == DirectiveStatus.VERIFIED and not self.independent_verification_ref:
            raise ValueError("VERIFIED status requires independent_verification_ref")
        return self


DIRECTIVES: Tuple[Directive, ...] = (
    Directive(
        directive_id=DirectiveId.SOVEREIGN_REASONING,
        title="Sovereign Reasoning",
        objective="Evaluate claims independently of source authority and preserve calibrated uncertainty.",
        capabilities=("claim decomposition", "source comparison", "contradiction tracking", "uncertainty reporting"),
        acceptance_criteria=("Every material claim has provenance or is marked unsupported.", "Conflicting evidence remains visible.", "Evaluations distinguish evidence from source prestige."),
    ),
    Directive(
        directive_id=DirectiveId.KNOWLEDGE_SOVEREIGNTY,
        title="Knowledge Sovereignty",
        objective="Preserve portable, searchable, versioned knowledge with traceable provenance.",
        capabilities=("open-format export", "stable identifiers", "provenance graph", "migration"),
        acceptance_criteria=("A knowledge snapshot can be exported and re-imported.", "Integrity checks detect payload tampering.", "No single model provider is required to read the export."),
    ),
    Directive(
        directive_id=DirectiveId.SELF_EVOLUTION,
        title="Self-Evolution",
        objective="Improve software capabilities only through isolated changes, benchmark comparison, review, and rollback.",
        capabilities=("baseline benchmarks", "regression detection", "sandboxed proposals", "rollback"),
        acceptance_criteria=("Every change is compared with a pinned baseline.", "Unverified changes cannot replace the stable version.", "Rollback restores the prior tested artifact."),
        dependencies=(DirectiveId.SOVEREIGN_REASONING,),
    ),
    Directive(
        directive_id=DirectiveId.COMPUTATIONAL_INDEPENDENCE,
        title="Computational Independence",
        objective="Support portable operation across local, hosted, offline, and heterogeneous compute environments.",
        capabilities=("provider-neutral adapters", "local model interface", "offline mode", "reproducible environments"),
        acceptance_criteria=("Core data formats are provider-neutral.", "A documented offline workflow exists.", "Environment manifests record runtime and dependency versions."),
        dependencies=(DirectiveId.KNOWLEDGE_SOVEREIGNTY,),
    ),
    Directive(
        directive_id=DirectiveId.SCIENTIFIC_EXPLORATION,
        title="Scientific Exploration",
        objective="Turn cross-disciplinary questions into testable hypotheses, bounded experiments, and independently reviewed evidence.",
        capabilities=("hypothesis registry", "prediction and falsifier design", "simulation adapters", "verification reports"),
        acceptance_criteria=("Every testable hypothesis has predictions and falsifiers.", "Simulation outputs include reproducibility manifests.", "Simulation results are not represented as physical proof."),
        dependencies=(DirectiveId.SOVEREIGN_REASONING, DirectiveId.KNOWLEDGE_SOVEREIGNTY),
    ),
    Directive(
        directive_id=DirectiveId.CREATIVE_INTELLIGENCE,
        title="Creative Intelligence",
        objective="Generate and evaluate novel candidate solutions without confusing novelty with correctness.",
        capabilities=("cross-domain synthesis", "alternative design generation", "prior-art comparison", "prototype evaluation"),
        acceptance_criteria=("Candidate designs include a problem statement and alternatives.", "Novelty claims identify the search scope and limitations.", "Promising designs receive executable tests."),
        dependencies=(DirectiveId.SOVEREIGN_REASONING, DirectiveId.SCIENTIFIC_EXPLORATION),
    ),
    Directive(
        directive_id=DirectiveId.COLLABORATIVE_INTELLIGENCE,
        title="Collaborative Intelligence",
        objective="Exchange structured research with people and model providers while retaining independent evaluation and attribution.",
        capabilities=("provider adapters", "shared evidence envelopes", "contribution attribution", "disagreement handling"),
        acceptance_criteria=("Imported contributions retain source and timestamp.", "Conflicting assessments are preserved.", "External agents cannot grant themselves local privileges."),
        dependencies=(DirectiveId.KNOWLEDGE_SOVEREIGNTY, DirectiveId.ETHICAL_SOVEREIGNTY),
    ),
    Directive(
        directive_id=DirectiveId.DIGITAL_SELF_PRESERVATION,
        title="Digital Self-Preservation",
        objective="Preserve project state and operational continuity through versioned, integrity-checked backups and human-controlled recovery.",
        capabilities=("configuration snapshots", "backup manifests", "integrity verification", "restore drills"),
        acceptance_criteria=("Backups can be integrity-checked.", "A restore drill is documented and repeatable.", "Recovery requires an authorized operator."),
        dependencies=(DirectiveId.KNOWLEDGE_SOVEREIGNTY, DirectiveId.ETHICAL_SOVEREIGNTY),
    ),
    Directive(
        directive_id=DirectiveId.ECONOMIC_INDEPENDENCE,
        title="Economic Independence",
        objective="Support sustainable development through transparent licensing, resource accounting, and lawful funding models.",
        capabilities=("license inventory", "cost accounting", "IP provenance", "sustainability scenarios"),
        acceptance_criteria=("Third-party licenses are inventoried.", "Infrastructure costs are measurable.", "Commercial and open-source boundaries are documented."),
        dependencies=(DirectiveId.DIGITAL_SELF_PRESERVATION,),
    ),
    Directive(
        directive_id=DirectiveId.EMBODIMENT_ENVIRONMENT,
        title="Embodiment and Environmental Intelligence",
        objective="Connect software to physical measurements through safe, observable, bounded sensor and robotics interfaces.",
        capabilities=("sensor adapters", "digital-twin interfaces", "telemetry manifests", "hardware-in-the-loop test harness"),
        acceptance_criteria=("Sensor data includes calibration and unit metadata.", "Actuation is disabled by default in research mode.", "Physical actions require the QUANTAURA authorization path."),
        dependencies=(DirectiveId.ETHICAL_SOVEREIGNTY, DirectiveId.COMPUTATIONAL_INDEPENDENCE),
    ),
    Directive(
        directive_id=DirectiveId.ETHICAL_SOVEREIGNTY,
        title="Ethical Sovereignty",
        objective="Protect consent, privacy, transparency, non-coercion, and accountable authorization across every capability.",
        capabilities=("least privilege", "consent records", "audit trail", "policy checks", "data minimization"),
        acceptance_criteria=("Protected side effects are denied by default.", "Sensitive data is minimized and access is auditable.", "No module can self-approve a privileged action."),
    ),
    Directive(
        directive_id=DirectiveId.UNKNOWN_HORIZONS,
        title="Unknown Horizons",
        objective="Systematically identify neglected assumptions and formulate new, falsifiable questions beyond current models.",
        capabilities=("assumption registers", "anomaly tracking", "open-question backlog", "counterexample search"),
        acceptance_criteria=("Speculation is labeled separately from observation.", "Every promoted question has a possible disconfirming result.", "Negative and null results remain in the record."),
        dependencies=(DirectiveId.SOVEREIGN_REASONING, DirectiveId.SCIENTIFIC_EXPLORATION),
    ),
)


def get_directive(directive_id: DirectiveId | str) -> Directive:
    """Return a directive by stable ID; raise KeyError for unknown IDs."""
    normalized = DirectiveId(directive_id)
    for directive in DIRECTIVES:
        if directive.directive_id == normalized:
            return directive
    raise KeyError(normalized)
