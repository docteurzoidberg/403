# Projet Gadgets — Notes techniques

## Contexte
Faisceau électrique pour boîtier toit — Peugeot 403 Break / Crazy Dust 2027.
Deux zones électriques distinctes : habitacle (voiture) et toit (boîtier étanche).

## Architecture générale
- **Batterie principale** (BAT) : 12V voiture, dans le coffre/habitacle
- **Batterie auxiliaire** (AUX) : LiFePO4, sur le toit dans le boîtier
- **ORION DC/DC isolé** : chargeur isolé sur le toit. Prend le 12V voiture (via harness CAR_TO_ROOF fils 17/18) et charge la batterie AUX. **Les masses IN et OUT sont complètement isolées.**
- **Faisceau CAR_TO_ROOF** : 18 fils, 400 cm, relie habitacle ↔ toit

## Équipements sur le toit (boîtier toit)
- ORION DC/DC (chargeur isolé)
- AUX LiFePO4 battery
- AUX_BUSBAR_PLUS / AUX_BUSBAR_MINUS (distribution AUX)
- FUSES_EQUIPMENTS (bloc distribution 4 voies)
- 4 relais : RELAY_SIRENE, RELAY_LEDBAR, RELAY_COMPRESSOR, RELAY_TRUMPET
- LEDBAR, SIRENE, COMPRESSOR, TRUMPETS_1/2, HP1/2

## Équipements dans l'habitacle
- BAT (batterie principale)
- BAT_BUS_PLUS / BAT_BUS_MINUS
- BAT_FUSE + BAT_SWITCH (coupe-circuit batterie)
- 4 switches de contrôle : SWITCH_SIRENE, SWITCH_LEDBAR, SWITCH_COMPRESSOR, SWITCH_TRUMPET
- AMP (amplificateur audio → HP1/HP2 sur le toit)
- SIRENE_MIC (micro PTT)

## Point ouvert CRITIQUE — Circuit de contrôle des switches
Les switches sont dans l'habitacle, les relais sont sur le toit dans le système AUX isolé.
**La source d'alimentation des bobines de relais n'est pas encore définie dans le schéma.**

Deux options en discussion :
- **Option A** : +12V voiture → SWITCH[IN] → SWITCH[OUT] → RELAY[TRIG] via harness. RELAY[MINUS] → masse AUX (ou masse voiture via harness). La bobine de relais relie les deux potentiels — acceptable électriquement car bobine = isolation galvanique du contact.
- **Option B** : AUX+ descend dans la voiture via harness → SWITCH[IN] → SWITCH[OUT] → RELAY[TRIG]. RELAY[MINUS] → masse AUX locale sur le toit.

**À clarifier avec DrZoid avant de câbler.**

## Architecture fichiers
`gadgets.yml` = **fichier de départ uniquement, ne plus modifier.**

Les 3 fichiers de travail actifs :
- `habitacle.yml` — habitacle/baie moteur → connecteur fixe côté voiture
- `car_to_roof.yml` — **faisceau AMOVIBLE** avec connecteurs aux deux bouts
- `toit.yml` — connecteur fixe côté toit → relais → équipements toit

**CAR_TO_ROOF = faisceau amovible** — doit pouvoir se déconnecter facilement. Choisir un connecteur multi-voies robuste, indexé, étanche (le toit est exposé aux intempéries).

## Circuit contrôle relais (décision prise)
- Switching côté masse (ground-side switching)
- AUX+ câblé localement sur le toit → RELAY[COIL+] × 4 (pas dans le harness)
- Harness : 1 fil par relais (RELAY[COIL-] → SWITCH habitacle) + 1 fil GND commun partagé
- Total fils contrôle relais dans harness : **5 fils** (petite section, signal uniquement)
- Le chemin AUX+ → bobine → masse châssis est acceptable (haute impédance, pratique standard)

## Points à corriger dans gadgets.yml
1. **Conflit de noms** : `TRUMPET_S_PLUS` et `TRUMPET_S_MINUS` définis en double (connecteur ferrule ET câble). Renommer l'un des deux.
2. **Alimentation switches** : ajouter la source d'alimentation manquante une fois le circuit de contrôle décidé.
3. **`FUSES_EQUIPMENTS` type** : changer "4-way fuse holder" → "bloc distribution 4 voies" (10 broches, pas 4).
4. **`AUX_BUSBAR_MINUS` pinlabels** : incohérence [m1,m2,m3,IN] — renommer pour plus de clarté.
5. **Broches busbars inutilisées** : BAT_BUS_PLUS et BAT_BUS_MINUS pins 3 et 4 jamais connectées.
6. **AMP alimentation** : non représentée dans les connexions.

## Questions restantes
- **AMP alimentation** : après contact (ACC/ignition). Protégé par fusible dédié. À ajouter dans habitacle.yml : source ACC + fusible AMP.
  - HP : 2 × 30W → courant HP ~2.7A chacun (4Ω) → section câble audio **1mm²** suffisant sur 4m
  - Classe D (~85%) : conso ≈ 70W → 7A → fusible **10A**
  - Classe AB (~55%) : conso ≈ 110W → 9A → fusible **15A**
  - Modèle AMP : TBD — fusible provisoire **15A** (couvre classe AB et D pour 60W sortie) — à réviser quand modèle connu
- **Trompettes** : solénoïde (+/-), déclenchement simultané des 2 trompettes via 1 switch. Dérivation Y confirmée (SPLICE_TRUMPET_PLUS / SPLICE_TRUMPET_MINUS). Les 2 trompettes s'activent en même temps.
- Type connecteur de passage CAR_SIDE/ROOF_SIDE : **À définir ensemble après validation câblage** — étape ultérieure
## Dimensionnement fusibles équipements (base 12V AUX)
- Sirène      : 100W → 8.3A  → fusible **10A**  — section **1.5mm²**
- Ledbar      : **220W** → 18.3A → fusible **20A** — section **2.5mm²** (confirmé par DrZoid le 2026-12-14, comme dans toit.yml)
  - Modèle 220 W : référence TBD — l'ancienne référence RIGIDON 63cm (162W) n'est plus retenue : <https://www.amazon.fr/RIGIDON-Lumineuse-Straight-V%C3%A9hicules-antibrouillard/dp/B0C3HDWYMH>
- Compresseur : ~190W → 15.8A → fusible **20A** — section **2.5mm²**
- Trompettes  : solénoïde 0.45A × 2 = **0.9A total** → fusible **2A** — section **1mm²** ✓ (déjà dans toit.yml)
- AMP         : puissance TBD — fusible ACC à dimensionner selon modèle AMP
- AUX_FUSE    : 50A (déjà défini) — couvre ORION + distribution totale
- BAT_FUSE    : TBD — à dimensionner selon charge totale (ORION max ~18A + AMP)
