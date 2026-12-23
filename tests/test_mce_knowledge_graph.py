from pydantic import ValidationError
import pytest

from quantaura.mce.models import KnowledgeEdge, KnowledgeNode, NodeType, RelationType
from quantaura.mce.store import (
    DuplicateRecordError,
    KnowledgeGraphStore,
    MissingNodeError,
)


def node(label: str, node_id: str) -> KnowledgeNode:
    return KnowledgeNode(
        node_id=node_id,
        node_type=NodeType.CONCEPT,
        canonical_label=label,
        domain_tags=("mathematics",),
        provenance=("test-fixture",),
    )


def edge(source: str, target: str, edge_id: str = "e1") -> KnowledgeEdge:
    return KnowledgeEdge(
        edge_id=edge_id,
        source_node_id=source,
        target_node_id=target,
        relation_type=RelationType.ANALOGOUS_TO,
        rationale="Structural analogy only; not a causal claim.",
        evidence_refs=("fixture:analogy-01",),
        confidence=0.5,
    )


def test_add_and_retrieve_nodes_and_edges():
    with KnowledgeGraphStore() as store:
        store.add_node(node("Topology", "n1"))
        store.add_node(node("Quantum states", "n2"))
        store.add_edge(edge("n1", "n2"))

        assert store.get_node("n1").canonical_label == "Topology"
        assert store.get_edge("e1").relation_type is RelationType.ANALOGOUS_TO
        assert store.verify_integrity()["ok"] is True


def test_edge_requires_existing_endpoints():
    with KnowledgeGraphStore() as store:
        with pytest.raises(MissingNodeError):
            store.add_edge(edge("missing-a", "missing-b"))


def test_duplicate_ids_are_rejected():
    with KnowledgeGraphStore() as store:
        store.add_node(node("First", "n1"))
        with pytest.raises(DuplicateRecordError):
            store.add_node(node("Second", "n1"))


def test_path_search_is_bounded_and_relation_filterable():
    with KnowledgeGraphStore() as store:
        for item in (node("A", "a"), node("B", "b"), node("C", "c")):
            store.add_node(item)
        store.add_edge(edge("a", "b", "ab"))
        store.add_edge(edge("b", "c", "bc"))

        assert [item.node_id for item in store.find_path("a", "c", max_depth=2)] == [
            "a", "b", "c"
        ]
        assert store.find_path("a", "c", max_depth=1) is None
        assert store.find_path(
            "a", "c", max_depth=3, relation_types=("SUPPORTS",)
        ) is None


def test_blank_labels_and_unknown_fields_are_rejected():
    with pytest.raises(ValidationError):
        KnowledgeNode(node_type=NodeType.CONCEPT, canonical_label="   ")
    with pytest.raises(ValidationError):
        KnowledgeNode(
            node_type=NodeType.CONCEPT,
            canonical_label="Valid",
            unreviewed_truth=True,
        )


def test_confidence_must_be_in_range():
    with pytest.raises(ValidationError):
        KnowledgeEdge(
            source_node_id="a",
            target_node_id="b",
            relation_type=RelationType.ANALOGOUS_TO,
            confidence=1.5,
        )
