#!/usr/bin/env python3
"""
Kabuto — Traduction état quantique swarm TQNM → vocabulaire méridiens KENTA.
Lit adn/adaptation_swarm_tqnm.yaml pour le mapping.
Appelle kabuto_adaptation_meridiens avec etat_agrege traduit.
Pont pur. Pas de logique métier.
"""
import os
import yaml
from pathlib import Path
from typing import Any, Dict

_REPO = Path(__file__).resolve().parents[2]
KENTA_ROOT = Path(os.environ.get("KENTA_ROOT", str(_REPO))).expanduser().resolve()
ADN_PATH = KENTA_ROOT / "adn" / "adaptation_swarm_tqnm.yaml"


def _charger_adn() -> dict:
    try:
        return yaml.safe_load(ADN_PATH.read_text(encoding="utf-8")) or {}
    except Exception:
        return {}


def _traduire(metadata: dict, adn: dict) -> str:
    """Traduit C, S, killed en etat_agrege méridien."""
    champs = adn.get("champs", {})
    C = float(metadata.get(champs.get("coherence", "C"), 0.5))
    S = float(metadata.get(champs.get("stress", "S"), 0.0))
    killed = bool(metadata.get(champs.get("killed", "killed"), False))

    mk = adn.get("mapping_killed", {})
    ms = adn.get("mapping_stress", {})
    mc = adn.get("mapping_coherence", {})

    if killed and C < float(mk.get("critique_si_C_lt", 0.20)):
        return "critique"
    if killed and mk.get("blocage_si_killed", True):
        return "blocage"
    if S > float(ms.get("blocage_si_S_gt", 0.50)):
        return "blocage"
    if C >= float(mc.get("equilibre_min", 0.55)):
        return "equilibre"
    if C >= float(mc.get("tension_min", 0.30)):
        return "tension"
    return "blocage"


def traduire_swarm(metadata: Dict[str, Any]) -> str:
    """TQNM swarm → état agrégé méridien (lecture ADN uniquement, sans toucher au compteur méridiens)."""
    return _traduire(metadata, _charger_adn())


def executer(metadata: Dict[str, Any]) -> Dict[str, Any]:
    etat_agrege = traduire_swarm(metadata)

    from core.bibliotheques.kabuto_adaptation_meridiens import executer as adapt
    result = adapt({
        "etat_agrege": etat_agrege,
        "etats_meridiens": [etat_agrege],
        "source": "swarm_tqnm",
        "step": metadata.get("step"),
        "alive": metadata.get("alive"),
    })

    return {
        "statut": "ok",
        "etat_agrege": etat_agrege,
        "C": metadata.get("C"),
        "S": metadata.get("S"),
        "killed": metadata.get("killed"),
        "adaptation": result,
    }
