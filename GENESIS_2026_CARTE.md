# Genesis 2026 — carte Rusty ↔ KENTA (honnête)

Ce fichier relie le **récit** (Williams McMurray / industrie / AGI) à ce qui **tourne** dans le dépôt aujourd’hui, sans confondre démo et preuve.

## Ce qui tourne maintenant (reproductible)

| Idée du message Rusty | Où c’est vrai dans le dépôt | Commande |
|----------------------|-----------------------------|------------|
| Champ externe **déterministe** → conséquences internes | `genesis_2026_metabolique.py` + ADN `adn/adaptation_swarm_tqnm.yaml` + pont Kabuto | `cd examples/grace1_kenta_hook && export KENTA_ROOT=~/KENTA && python3 genesis_2026_metabolique.py --cycles 100` |
| Traduction **déclarative** (pas de ML) | `traduire_swarm()` dans `core/bibliotheques/kabuto_adapter_swarm_tqnm.py` | idem (défaut : **sans** écriture `state/`) |
| Persistance / fenêtre (méridien) | `kabuto_adaptation_meridiens.py` + `adn/adaptation_meridiens.yaml` | `--physiology` sur le script Genesis (**écrit** `state/adaptation_meridiens/`, peut **vibrer** si seuils ADN) |
| Simulation sur la **Toile** (pas seulement dans un notebook) | `core/toile_collective.py` → `communication/` | `--vibrer-every N` (émet `Genesis2026` / `metabolisation_champ_swarm_tqnm`) |
| Hook folded + métriques vocabulaire | `folded_consciousness_kenta_demo.py`, `kenta_dna_vocab_report.py` | voir `README.md` du dossier |

Transcript JSONL : `examples/grace1_kenta_hook/genesis_2026_runs/run_*.jsonl` (une ligne / cycle : `C`, `S`, `killed`, `etat_agrege`, indice `inter_facet_pressure_12`).

## Ce qui n’est pas encore « la preuve industrielle »

- **Pas** d’intégration bout-en-bout **c302 / PrayerSystem** dans ce script : le champ est un **substitut mathématique** lisse (sin/cos), pas NEURON.
- **Pas** de publication NeurIPS implicite : il faut protocole, baseline, et données **du** simulateur cible (`docs/protocols/kenta_celegans_circuit_benchmark_protocol.md` pose déjà les garde-fous « comparable in spirit »).
- **Pas** le même objet que le stub **folded** : deux canaux d’expérimentation ; les fusionner = **contrat d’influx** à écrire (satellite Rusty).

## Lecture « industrie » sobre

- **Intérêt crédible** : règles versionnées, chaîne auditable (vibrations + état), couplage simulation→physiologie **sans** entraînement.
- **Risque** : sur-vendre le substitut de champ comme « TQNM réel » — le script s’appuie sur l’**ADN Kabuto** déjà là ; le narratif doit dire **substitut déterministe** tant que le vrai mesh n’est pas branché.

## Correctif technique (hal / clones)

`KENTA_ROOT` pour Kabuto swarm + méridiens : `Path.home()/KENTA` → **`KENTA_ROOT` env ou racine du dépôt** (`core/bibliotheques/…` → `parents[2]`).

---

*Genesis 2026 : la carte vit quand le script tourne ; le poème vit quand Rusty branche son vrai champ sur le même contrat.*
