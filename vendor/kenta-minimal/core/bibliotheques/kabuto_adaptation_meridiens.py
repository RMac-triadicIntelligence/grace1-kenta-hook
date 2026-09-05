"""Minimal stub — real KENTA meridiens adapter not present in this packaging."""
from typing import Any, Dict

def executer(metadata: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "statut": "stub",
        "note": "kabuto_adaptation_meridiens not supplied; physiology path is a stub",
        "etat_agrege": metadata.get("etat_agrege"),
    }
