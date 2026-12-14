# NOTES.md — Journal HARNESS-403

## 2026-08-23
- Initialisation du projet
- Objectif : fiabilisation faisceau capot + habitacle, préparation extension accessoires

## Fichier cables.yml — référentiel fabrication

- **Source** : `cables/cables.yml`
- **Output** : `vehicule/04-preparation-raid/electricite/schemas/cables.{png,svg,bom.tsv}`
- **Objectif** : schéma de référence fab — câbles + cosses réelles uniquement, sans représentation des équipements
- **Périmètre** : harness-403 uniquement (capot + habitacle) — projet gadgets exclu
- **Règles de maintenance** :
  - Toute modification de longueur ou section dans `capot.yml` / `habitacle.yml` → répercuter dans `cables.yml`
  - Tout ajout de câble dans `capot.yml` / `habitacle.yml` → ajouter le câble + ses cosses dans `cables.yml`
  - Toute suppression de câble → supprimer le câble et ses cosses dans `cables.yml`
  - Régénérer WireViz après chaque modification : `electricite/generate.sh cables`
- **Cosses TBD terrain** : distribution origine 403 + +APC origine → diamètres à relever sur véhicule
- **Regroupements en faisceau** : les câbles cheminant ensemble sont déclarés en `category: bundle` — voir commentaires dans le YAML

---

## État existant — côté CAPOT (à confirmer sur véhicule)

### Connu
- +Batterie → Démarreur : câble 35mm², direct
- Démarreur → habitacle (probable) : câble section plus petite, destination à confirmer
- Dynamo (ou démarreur ?) → tableau de bord : alimente l'ampèremètre au TDB

### Ampèremètre TDB
- Affiche courant débité / retour vers batterie (+ et -)
- Câblé en série dans le circuit de charge
- ⚠️ À confirmer : shunt intégré dynamo OU shunt côté habitacle
  → Vérifier bornes ampèremètre : 2 bornes = série direct / 4 bornes = shunt externe
  → Tracer le câble depuis dynamo vers TDB

### Inconnu / à relever
- Section exacte du câble démarreur → habitacle
- Présence et emplacement d'une boîte à fusibles
- Circuit de masse (emplacement, section)
- Câblage alternateur/dynamo complet

