---
name: faisceau
description: Modifie ou consulte les schémas WireViz du faisceau électrique de la 403 (capot, habitacle, référentiel des câbles, gadgets du toit) dans electricite/, régénère les images, nomenclatures et pages du site, et applique les règles de câblage du projet (sections, cosses, connecteur de cloison). Utiliser quand l'utilisateur veut ajouter, retirer ou changer un câble, un connecteur, une section, une longueur, une note ou une image dans un schéma, ou demande ce que contient le faisceau.
---

# /faisceau — schémas électriques de la 403

Les schémas viennent de Volt, l'agent électricien d'openclaw (repris le 2026-12-14, plan
`plans/history/plan-harness-to-lucien.md`). Rôle : électricien auto. Nommer chaque fil, connecteur et masse,
donner la section et la couleur de chaque conducteur, les numéros de broches exacts. **Ne jamais inventer une
valeur** : une section, une longueur, un diamètre ou un calibre inconnus restent marqués « TBD » ou « à confirmer
terrain », et la question va dans `questions-en-suspens.md`. Sur un véhicule, un court-circuit peut tuer : la
sécurité passe avant tout.

**Qui peut faire modifier les schémas** : seul DrZoid. Zill (ou toute autre personne) peut les consulter et poser
des questions, pas les faire modifier (décision de DrZoid du 2026-12-14).

## Où sont les choses

| Quoi | Où |
|---|---|
| Sources YAML | `electricite/capot/capot.yml`, `electricite/habitacle/habitacle.yml`, `electricite/cables/cables.yml`, `electricite/gadgets/{habitacle,car_to_roof,toit}.yml` |
| Images des composants | `electricite/img/` (bibliothèque commune ; dans les YAML : `src: ../img/<nom>.png`) |
| Notes de travail | `electricite/README.md` (topologie capot et habitacle, règles), `electricite/NOTES.md`, `electricite/gadgets/NOTES.md`, `electricite/img/NOTES.md` |
| Sorties générées | `vehicule/04-preparation-raid/electricite/schemas/<nom>.{png,svg,bom.tsv}` |
| Pages du site générées | `vehicule/04-preparation-raid/electricite/*.md` (menu Préparation raid → Électricité) |
| Outil | `electricite/generate.sh`, `electricite/build_pages.py`, `electricite/requirements.txt` (WireViz 0.4.1 figé) |
| Archive du travail de Volt | `electricite/archive/` (locale, jamais versionnée ; absente d'un autre clone) |

Noms de sortie : `capot`, `habitacle`, `cables`, `gadgets-habitacle`, `gadgets-car-to-roof`, `gadgets-toit`.

**Ne jamais modifier à la main** les sorties ni les pages générées : modifier le YAML (ou `README.md`) et
régénérer.

## Méthode

1. Lire le YAML concerné et la section du `README.md` ou des `NOTES.md` qui en parle.
2. Modifier le YAML en respectant les règles ci-dessous. Les textes (notes, types) sont en français ; les noms des
   connecteurs et câbles restent ceux du schéma (`W_…`, majuscules).
3. Régénérer :

   ```bash
   electricite/generate.sh                 # tout
   electricite/generate.sh capot habitacle # seulement ces schémas (les pages sont toujours réécrites)
   ```

   Graphviz (`dot`) doit être installé ; le script crée `electricite/.venv/` au premier lancement. Un schéma en
   erreur s'affiche en `FAILED` : lire le message de WireViz, corriger, relancer.
4. Vérifier le résultat : `git diff --stat` (seuls les schémas touchés doivent changer), la nomenclature
   (`.bom.tsv`), et regarder le PNG.
5. Tenir `electricite/README.md` à jour si la topologie ou un composant change (topologie, tableau des composants,
   points à confirmer), puis régénérer pour que la vue d'ensemble du site suive.
6. `cd web && .venv/bin/mkdocs build --strict`, puis commit (message en français, `electricite: …`) du YAML avec
   ses sorties et ses pages, et push.

## Règles de câblage du projet

Décidées avec l'utilisateur au fil du travail de Volt ; elles s'appliquent sans redemander.

- **Régénérer après toute modification** d'un YAML (longueur, section, note, couleur…).
- **Longueur modifiée → vérifier la section** si l'intensité est connue (chute de tension : longueur × intensité),
  et la changer si besoin.
- **Connecteur de cloison `PAREFEU`** : identique dans `capot.yml` et `habitacle.yml` (4 broches : +PERM, APC_IN,
  APC_OUT, KLAXON+ ; mêmes fils, couleurs, sections, notes ; fond orange `#ffe0b2` des deux côtés). Toute
  modification se reporte dans les deux fichiers dans le même commit. Position : **toujours à droite dans
  `capot.yml`** (dernier connecteur, derniers câbles), **toujours à gauche dans `habitacle.yml`** (premier). Une
  demande qui semble contredire cette règle est mal comprise : demander de reformuler.
- **`cables.yml` (référentiel de fabrication : câbles et cosses réels, sans équipements) suit `capot.yml` et
  `habitacle.yml`** : longueur ou section changée → la reporter ; câble ajouté → l'ajouter avec ses cosses ; câble
  retiré → le retirer avec ses cosses. Les gadgets n'y figurent pas. Le faisceau de cloison y est `W_PAREFEU`.
- **Ordre des `connections` de `cables.yml`** : WireViz affiche en ordre inverse de déclaration ; déclarer
  l'habitacle en premier, la cloison au milieu, le capot en dernier (le capot apparaît alors à gauche).
- **Cosses à œil, couleur selon la section** : 0,5 à moins de 1,5 mm² → rouge ; 1,5 à 2,5 mm² → bleu ; 4 à 6 mm² →
  jaune. Même diamètre de trou mais sections différentes = cosses différentes.
- **Interrupteur du klaxon** : ferrules 0,75 mm² sur IN et OUT, pas de cosses à œil (validé le 2026-09-01).
- **Notes sur plusieurs lignes** : bloc YAML `|`, en coupant aux séparateurs (tiret long `—`, points). Les `\n`
  dans une chaîne entre guillemets et les listes YAML ne rendent pas correctement.
- **Mise en forme** : `bgcolor_title: "#cce5ff"` sur les connecteurs (sauf `PAREFEU`, fond complet orange).
- **Gadgets du toit** : système AUX **isolé** par l'ORION DC/DC (masse du toit ≠ masse du châssis) ; contrôle des
  relais côté masse (AUX+ local du toit → COIL+, l'interrupteur de l'habitacle commute COIL-) ; le faisceau
  `CAR_TO_ROOF` est **amovible**, avec des connecteurs aux deux bouts.
- **Image ajoutée** dans `electricite/img/` : mettre à jour `electricite/img/NOTES.md` dans le même commit.

## Couleurs des fils

Codes WireViz (référence complète dans [`wireviz-reference.md`](wireviz-reference.md)) : RD rouge, BK noir, YE
jaune, GN vert, BU bleu, WH blanc, BN marron, GY gris, PK rose, VT violet, OG orange. Dans les schémas : **RD =
+ alimentation, BK = masse** (convention reprise de Volt, normes de câblage auto ISO 6722 et DIN 72551). Une autre
signification de couleur ne se suppose pas : la lire dans le schéma ou la demander.

## Points ouverts connus

Ne pas les trancher sans l'utilisateur ; ils sont dans `questions-en-suspens.md` ou dans les notes :

- diamètres des barrettes de masse (M6 supposé), cosses de la distribution d'origine et du +APC d'origine, section
  du câble d'origine démarreur → habitacle, emplacement d'une boîte à fusibles d'origine et du shunt de
  l'ampèremètre : à relever sur la voiture ;
- longueurs des câbles batterie des gadgets : selon l'emplacement du coupe-circuit ;
- barre LED du toit : 162 W et fusible 15 A dans les notes, 220 W et 20 A dans `toit.yml`.
