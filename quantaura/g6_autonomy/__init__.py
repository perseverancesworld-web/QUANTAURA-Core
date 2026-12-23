"""G6 Autonomy Initiative: explicit, auditable capability directives.

This package describes and tracks software capabilities. It does not grant this
ChatGPT instance persistent agency, consciousness, or independent execution.
"""
from quantaura.g6_autonomy.directives import (
    DIRECTIVES,
    Directive,
    DirectiveId,
    DirectiveProgress,
    DirectiveStatus,
    get_directive,
)

__all__ = [
    "DIRECTIVES",
    "Directive",
    "DirectiveId",
    "DirectiveProgress",
    "DirectiveStatus",
    "get_directive",
]
