"""SQLite-backed MCE knowledge graph with provenance-preserving edges."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from collections import deque
from pathlib import Path
from typing import Iterable

from pydantic import ValidationError

from quantaura.mce.models import KnowledgeEdge, KnowledgeNode, canonical_json


class KnowledgeGraphError(ValueError):
    """Base error for invalid knowledge graph operations."""


class DuplicateRecordError(KnowledgeGraphError):
    """Raised when a record identifier already exists."""


class MissingNodeError(KnowledgeGraphError):
    """Raised when an edge references a node that does not exist."""


class KnowledgeGraphStore:
    """Small deterministic graph store; SQLite is the v0.1 persistence backend."""

    def __init__(self, database: str | Path = ":memory:") -> None:
        self.database = str(database)
        self._connection = sqlite3.connect(self.database)
        self._connection.row_factory = sqlite3.Row
        self._connection.execute("PRAGMA foreign_keys = ON")
        self._initialize()

    def close(self) -> None:
        self._connection.close()

    def __enter__(self) -> "KnowledgeGraphStore":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def _initialize(self) -> None:
        with self._connection:
            self._connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS mce_nodes (
                    node_id TEXT PRIMARY KEY,
                    payload TEXT NOT NULL,
                    integrity_hash TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS mce_edges (
                    edge_id TEXT PRIMARY KEY,
                    source_node_id TEXT NOT NULL REFERENCES mce_nodes(node_id),
                    target_node_id TEXT NOT NULL REFERENCES mce_nodes(node_id),
                    relation_type TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    integrity_hash TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_mce_edges_source
                    ON mce_edges(source_node_id);
                CREATE INDEX IF NOT EXISTS idx_mce_edges_target
                    ON mce_edges(target_node_id);
                CREATE INDEX IF NOT EXISTS idx_mce_edges_relation
                    ON mce_edges(relation_type);
                """
            )

    @staticmethod
    def _digest(payload: str) -> str:
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def add_node(self, node: KnowledgeNode) -> str:
        payload = canonical_json(node)
        digest = self._digest(payload)
        try:
            with self._connection:
                self._connection.execute(
                    "INSERT INTO mce_nodes(node_id, payload, integrity_hash) VALUES (?, ?, ?)",
                    (node.node_id, payload, digest),
                )
        except sqlite3.IntegrityError as exc:
            raise DuplicateRecordError(f"node already exists: {node.node_id}") from exc
        return digest

    def add_edge(self, edge: KnowledgeEdge) -> str:
        payload = canonical_json(edge)
        digest = self._digest(payload)
        try:
            with self._connection:
                self._connection.execute(
                    """INSERT INTO mce_edges(
                        edge_id, source_node_id, target_node_id, relation_type,
                        payload, integrity_hash
                    ) VALUES (?, ?, ?, ?, ?, ?)""",
                    (
                        edge.edge_id,
                        edge.source_node_id,
                        edge.target_node_id,
                        edge.relation_type.value,
                        payload,
                        digest,
                    ),
                )
        except sqlite3.IntegrityError as exc:
            message = str(exc)
            if "FOREIGN KEY" in message:
                raise MissingNodeError(
                    "both edge endpoints must exist before adding an edge"
                ) from exc
            raise DuplicateRecordError(f"edge already exists: {edge.edge_id}") from exc
        return digest

    def get_node(self, node_id: str) -> KnowledgeNode | None:
        row = self._connection.execute(
            "SELECT payload, integrity_hash FROM mce_nodes WHERE node_id = ?",
            (node_id,),
        ).fetchone()
        if row is None:
            return None
        if self._digest(row["payload"]) != row["integrity_hash"]:
            raise KnowledgeGraphError(f"integrity check failed for node: {node_id}")
        return KnowledgeNode.model_validate_json(row["payload"])

    def get_edge(self, edge_id: str) -> KnowledgeEdge | None:
        row = self._connection.execute(
            "SELECT payload, integrity_hash FROM mce_edges WHERE edge_id = ?",
            (edge_id,),
        ).fetchone()
        if row is None:
            return None
        if self._digest(row["payload"]) != row["integrity_hash"]:
            raise KnowledgeGraphError(f"integrity check failed for edge: {edge_id}")
        return KnowledgeEdge.model_validate_json(row["payload"])

    def list_edges(self, node_id: str | None = None) -> list[KnowledgeEdge]:
        if node_id is None:
            rows = self._connection.execute(
                "SELECT edge_id FROM mce_edges ORDER BY edge_id"
            ).fetchall()
        else:
            rows = self._connection.execute(
                """SELECT edge_id FROM mce_edges
                   WHERE source_node_id = ? OR target_node_id = ?
                   ORDER BY edge_id""",
                (node_id, node_id),
            ).fetchall()
        return [self.get_edge(row["edge_id"]) for row in rows]  # type: ignore[misc]

    def find_path(
        self,
        start_node_id: str,
        end_node_id: str,
        *,
        max_depth: int = 4,
        relation_types: Iterable[str] | None = None,
    ) -> list[KnowledgeNode] | None:
        """Return a shortest undirected path; analogous edges remain explicitly typed.

        Traversal does not imply causation or evidentiary support. Callers must inspect
        each returned edge separately before interpreting the path.
        """
        if max_depth < 0:
            raise ValueError("max_depth must be non-negative")
        if self.get_node(start_node_id) is None or self.get_node(end_node_id) is None:
            return None
        if start_node_id == end_node_id:
            return [self.get_node(start_node_id)]  # type: ignore[list-item]

        allowed = set(relation_types) if relation_types is not None else None
        queue = deque([(start_node_id, [start_node_id])])
        visited = {start_node_id}
        while queue:
            current, path = queue.popleft()
            if len(path) - 1 >= max_depth:
                continue
            rows = self._connection.execute(
                """SELECT source_node_id, target_node_id, relation_type
                   FROM mce_edges
                   WHERE source_node_id = ? OR target_node_id = ?
                   ORDER BY edge_id""",
                (current, current),
            ).fetchall()
            for row in rows:
                if allowed is not None and row["relation_type"] not in allowed:
                    continue
                neighbor = (
                    row["target_node_id"]
                    if row["source_node_id"] == current
                    else row["source_node_id"]
                )
                if neighbor in visited:
                    continue
                next_path = path + [neighbor]
                if neighbor == end_node_id:
                    return [self.get_node(item) for item in next_path]  # type: ignore[list-item]
                visited.add(neighbor)
                queue.append((neighbor, next_path))
        return None

    def verify_integrity(self) -> dict[str, object]:
        """Verify stored payload hashes without changing any records."""
        failures: list[str] = []
        for table, key in (("mce_nodes", "node_id"), ("mce_edges", "edge_id")):
            rows = self._connection.execute(
                f"SELECT {key}, payload, integrity_hash FROM {table} ORDER BY {key}"
            ).fetchall()
            for row in rows:
                if self._digest(row["payload"]) != row["integrity_hash"]:
                    failures.append(f"{table}:{row[key]}")
        return {
            "ok": not failures,
            "checked_nodes": self._connection.execute(
                "SELECT COUNT(*) FROM mce_nodes"
            ).fetchone()[0],
            "checked_edges": self._connection.execute(
                "SELECT COUNT(*) FROM mce_edges"
            ).fetchone()[0],
            "failures": failures,
        }
