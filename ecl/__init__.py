"""ECL (v1, certification engine) + EGC (v2, Evidence-Gated Consolidation) reference implementation."""
from .core import ECL, geometric_checkpoints
from .egc import EGC, KernelMemory
from .evalue import MixtureBettingEProcess

__all__ = ["ECL", "EGC", "KernelMemory", "MixtureBettingEProcess", "geometric_checkpoints"]
__version__ = "2.0.0"
