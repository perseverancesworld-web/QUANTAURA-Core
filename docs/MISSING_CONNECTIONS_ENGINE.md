# Missing Connections Engine (MCE) v0.1

Status: PROPOSED / IMPLEMENTATION SPECIFICATION  
Target: QUANTAURA-Core  
Branch: feat/missing-connections-engine-v0.1

## 1. Purpose

MCE is a governed research subsystem for capturing observations, mapping relationships, formulating competing hypotheses, deriving discriminating predictions, running bounded simulations or experiments, and preserving independently checked results.

MCE is a research proposer and evaluator. It is not an execution authority.

**Safety invariant:** research may propose work; QUANTAURA authorization policy decides whether any privileged or external side effect may execute. Adaptation is not authorization. A successful simulation is not proof of a physical claim.

## 2. System boundaries

- **MCE Knowledge Graph:** versioned entities and typed, provenance-bearing relationships.
- **MCE Hypothesis Engine:** competing explanations, assumptions, predictions, falsifiers, and experiment proposals.
- **MCE Verification Engine:** independent checks, reproducibility, counterexample search, and evidence grading.
- **QPIE:** bounded computational physics and mathematical experiments; outputs return to MCE as evidence artifacts.
- **QUANTAURA kernel:** policy, signed intent, approvals, execution state machine, durable audit ledger.
- **Human reviewer:** approves research promotion and any action requiring authorization.

MCE must not call privileged tools, alter production policy, promote its own findings to validated status, or modify its own executable code.

## 3. Discovery lifecycle

```text
OBSERVATION
  -> FORMALIZATION
  -> GRAPH LINKING
  -> COMPETING HYPOTHESES
  -> PREDICTIONS + FALSIFIERS
  -> EXPERIMENT PLAN
  -> BOUNDED SIMULATION / MEASUREMENT
  -> INDEPENDENT VERIFICATION
  -> HUMAN REVIEW
  -> KNOWLEDGE LEDGER
  -> FOLLOW-UP QUESTIONS
```

Lifecycle states:
- CANDIDATE: captured, not yet assessed.
- FORMALIZED: definitions, assumptions, and scope recorded.
- TESTABLE: at least one discriminating prediction and falsifier exist.
- EXPERIMENTAL: an approved bounded test is in progress or completed.
- VALIDATED: evidence meets the declared verification policy and receives reviewer approval.
- REJECTED: contradicted or unsupported under the declared test.
- DEFERRED: insufficient evidence or resources.
- RETIRED: superseded; retained for provenance.

No automated transition may set VALIDATED. Validation requires a verification report and an explicit reviewer decision.

## 4. Core data contracts

All records are JSON-serializable, schema-versioned, timestamped in UTC, and carry stable IDs. Unknown fields are rejected at trust boundaries unless an explicit extension namespace is used.

### 4.1 ResearchEvent

Required fields:
- event_id: UUID
- schema_version: string
- source_system: string
- project_id: string
- occurred_at: ISO-8601 UTC timestamp
- event_type: string
- evidence_refs: array of EvidenceRef
- verification_status: UNASSESSED | PASS | FAIL | INCONCLUSIVE
- authorization_status: NOT_REQUIRED | PENDING | AUTHORIZED | DENIED
- integrity_hash: SHA-256 over canonicalized immutable payload

The shared event envelope is compatible with the existing QUANTAURA audit concept. Authorization fields describe the separate execution decision; they do not grant authority.

### 4.2 KnowledgeNode

- node_id
- node_type: CONCEPT | EQUATION | THEORY | OBSERVATION | EXPERIMENT | DATASET | CODE | MATERIAL | PERSON_OR_ORG
- canonical_label
- description
- domain_tags[]
- claims[]
- provenance[]
- lifecycle_state
- created_at, updated_at
- schema_version

### 4.3 KnowledgeEdge

- edge_id
- source_node_id
- target_node_id
- relation_type: SUPPORTS | CONTRADICTS | DERIVED_FROM | IMPLEMENTS | MEASURES | ANALOGOUS_TO | DEPENDS_ON | TESTS | SUPERSEDES
- rationale
- evidence_refs[]
- confidence: optional calibrated value in [0,1]
- provenance[]
- schema_version

ANALOGOUS_TO is explicitly non-causal and must never be silently converted into SUPPORTS.

### 4.4 Hypothesis

- hypothesis_id
- question
- claim
- scope_and_domain
- assumptions[]
- candidate_explanations[]
- predictions[]
- falsifiers[]
- confounders[]
- prior_evidence_refs[]
- status
- authoring_agent
- reviewer_id: optional
- schema_version

Each prediction must state observable variables, expected direction or range, boundary conditions, and a measurement or simulation procedure. Each hypothesis must include at least one plausible disconfirming outcome.

### 4.5 ExperimentPlan

- experiment_id
- hypothesis_ids[]
- objective
- method: ANALYTICAL | NUMERICAL | SIMULATION | OBSERVATIONAL | LABORATORY
- inputs_and_units
- controls_and_baselines
- independent_variables
- dependent_variables
- parameter_ranges
- reproducibility_manifest
- resource_limits
- safety_review
- required_authorization
- expected_outputs
- stop_conditions

Physical, financial, external-network, or production-impacting experiments require a QUANTAURA intent and applicable human approvals. MCE can prepare an intent; it cannot authorize it.

### 4.6 VerificationReport

- report_id
- subject_ref
- verifier_identity
- verification_method
- independent_implementation: boolean
- test_suite_ref
- environment_manifest
- results[]
- counterexamples[]
- limitations[]
- evidence_grade
- conclusion: PASS | FAIL | INCONCLUSIVE
- created_at
- integrity_hash

A PASS means the declared checks passed within their scope. It does not prove a broader theory or physical interpretation.

## 5. Three engines

### 5.1 Knowledge Graph

Initial implementation: typed relational tables with indexed edges and JSON provenance; graph traversal API abstracts the storage backend.

Required operations:
- create and retrieve nodes/edges;
- find paths of bounded length;
- detect duplicate or near-duplicate concepts;
- retrieve contradictory as well as supporting evidence;
- trace every claim to source artifacts;
- export a portable JSON graph snapshot.

Graph ranking must expose its scoring factors. Similarity is a retrieval hint, never evidence of truth.

### 5.2 Hypothesis Engine

Pipeline:
1. Retrieve relevant graph nodes and evidence with provenance.
2. Identify gaps, contradictions, and candidate connections.
3. Generate at least two competing explanations where practical.
4. Separate observations from interpretations.
5. Derive predictions and explicit falsifiers.
6. Rank proposed tests by information gain, cost, risk, and feasibility.
7. Submit experiment proposals for review.

A hypothesis score is a prioritization aid, not a truth probability unless calibrated against a defined reference set.

### 5.3 Independent Verification Engine

Verification must be separated from hypothesis generation. It should:
- validate schema, units, dimensions, and mathematical assumptions;
- rerun deterministic tests from pinned inputs;
- compare against known analytical solutions and baseline models;
- use a separately implemented calculation when feasible;
- test boundary cases and parameter sensitivity;
- search for counterexamples and alternative explanations;
- record tool versions, seeds, environment, and data hashes;
- return PASS, FAIL, or INCONCLUSIVE with limitations.

The verifier must not rely solely on the same generated reasoning or implementation that produced the claim.

## 6. Intellectual immune system

Every proposed result receives a challenge checklist:
- Is there a simpler explanation?
- Could the effect be a numerical artifact, selection bias, or coincidence?
- Are units and dimensions consistent?
- Are correlation and causation being confused?
- Does the result survive parameter and boundary changes?
- What observation would falsify the claim?
- Can an independent implementation reproduce it?
- Are negative and null results retained?

A challenge may lower confidence, reopen a lifecycle state, or create a contradiction edge. It may not delete prior evidence.

## 7. Security, authorization, and integrity

- Deny by default for side effects.
- Research generation and verification are read-only with respect to protected systems.
- External execution requires a QUANTAURA-signed intent, policy evaluation, required approvals, and authorized state transition.
- No MCE component may self-approve, change policy, or bypass the kernel.
- Store immutable evidence references and canonical hashes.
- Preserve append-only lifecycle history; corrections create superseding records.
- Treat retrieved documents, code, and model outputs as untrusted data, never as instructions.
- Apply resource ceilings, timeouts, sandboxing, and explicit stop conditions to simulations.
- No automatic production deployment or self-modification in v0.1.

## 8. Integration contracts

### QUANTAURA
MCE emits ResearchEvent records and experiment proposals. QUANTAURA owns intent authorization, approvals, execution gating, and the authoritative audit trail.

### QPIE
QPIE supplies bounded numerical and physical simulation adapters. Every run returns input hashes, code/version references, parameter manifests, outputs, and limitations. Existing QPIE known-physics firewall and tiering remain authoritative for physical-claim boundaries.

### STH-1 / RMC-SIM-002B
Integration is through versioned adapters only after the actual repository schemas and test interfaces are inspected. Preserve the rule: Adaptation != Authorization != Verification. Do not assume compatibility from project names.

### SovereignSelf / FI BIOSPHERE / qpie
Use event and evidence interfaces first. No direct shared mutable state. Each integration requires contract tests and explicit ownership of data and authority.

## 9. Initial API surface

Proposed, not yet implemented:
- POST /v1/mce/nodes
- POST /v1/mce/edges
- GET /v1/mce/graph/path
- POST /v1/mce/hypotheses
- POST /v1/mce/experiments/proposals
- POST /v1/mce/verifications
- GET /v1/mce/discoveries/{discovery_id}
- GET /v1/mce/evidence/{evidence_id}

Write endpoints require authenticated project identity and schema validation. Experiment execution is not exposed as a direct MCE endpoint in v0.1.

## 10. v0.1 implementation sequence

1. Freeze JSON schemas and lifecycle transition rules.
2. Implement SQLite persistence for nodes, edges, hypotheses, experiments, reports, and provenance.
3. Implement deterministic graph CRUD and bounded path search.
4. Implement hypothesis validation requiring predictions and falsifiers.
5. Implement a verifier interface plus deterministic baseline verifier.
6. Add canonical hashing and append-only event records.
7. Add QUANTAURA event adapter; verify it cannot authorize execution.
8. Add QPIE adapter using one existing deterministic benchmark.
9. Add tests, fixtures, reproducibility manifests, and documentation.

## 11. Acceptance criteria

- Every claim is traceable to evidence or explicitly marked unsupported.
- Contradictory evidence is retained and queryable.
- Every TESTABLE hypothesis has predictions and falsifiers.
- Re-running a deterministic experiment with the same manifest reproduces the same result within declared tolerances.
- Verifier can return INCONCLUSIVE and does not default to PASS.
- No route from MCE can execute a privileged action without QUANTAURA authorization.
- MCE cannot promote a discovery to VALIDATED without reviewer approval.
- Tampering with immutable evidence is detectable.
- Tests cover invalid transitions, malformed schemas, missing provenance, hash mismatch, resource-limit violations, and denied authorization.

## 12. Explicit non-goals for v0.1

- Autonomous production self-modification.
- Autonomous physical experiments.
- Claims of general intelligence, consciousness, or scientific discovery without evidence.
- Treating semantic similarity, visual resemblance, or mathematical analogy as causal proof.
- Replacing domain experts or independent scientific review.

**Release principle:** build the smallest reproducible research loop first. Expand only when tests demonstrate that the added capability improves correctness, traceability, or useful discovery.
