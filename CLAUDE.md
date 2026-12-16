# Projet Peugeot 403 Break — Crazy Dust 2027

## Contexte du projet

Préparation à la participation au raid **Crazy Dust** (édition 2027) à bord d'une **Peugeot 403 break**.

Le projet couvre deux axes parallèles :
1. **Le véhicule** — achat, préparation export, restauration au Maroc, préparation raid
2. **Le raid** — inscription, logistique, dossier de sponsoring éventuel

Documentation en français. Une version anglaise est envisagée pour le sponsoring ; rien n'est rédigé en anglais pour l'instant.

Surnom du projet : **la Crazy 403**.

## Statut actuel

*Mis à jour le 2026-12-16.*

- Véhicule : récupéré, à la maison depuis le 2026-07-10 ; préparation export en cours (voir son `suivi.md`)
- Raid : édition 2027 publiée (14 au 21 novembre 2027) ; inscription faite (2026-12-15, acompte payé)
- Sponsoring : dossiers rédigés (générique et Norauto), rien d'envoyé

## Agents du projet

Deux agents travaillent sur ce dépôt :

| Agent | Où | Ce qu'il fait |
|---|---|---|
| **Claude Code** | sur le PC de DrZoid, dans ce dépôt | travail de fond : site, structure, plans, skills, documents |
| **Lucien** | agent du village my-ai-village (Hermes), bot Discord « Lucien » dans le salon #crazy-dust, où Zill suit aussi le projet | le quotidien demandé sur Discord : listes, journaux, budget, questions en suspens, schémas du faisceau (modifiés seulement à la demande de DrZoid) ; il commite dans son propre clone et publie par `publish-403` ; avec Zill, il ne traite que la Crazy 403 |

- Lucien a remplacé Dusty (agent openclaw, arrêté le 2026-12-14) : voir `plans/history/plan-lucien-handover.md` (local).
- Le dépôt peut changer sans Claude Code : faire un `git fetch` et comparer à `origin/main` en début de séance.
- Les skills `/todo`, `/journal`, `/budget` et `/faisceau` de ce dépôt ont leur copie chez Lucien : quand l'un d'eux change,
  toujours prévenir une séance du village (dépôt my-ai-village) : elle reporte le changement et le réinstalle (les skills
  de Lucien sont verrouillés dans son profil, seule une installation depuis le dépôt du village les change).
- Le dépôt et le site sont publics : aucun identifiant Discord, adresse locale ni jeton dans un fichier versionné
  (`web/scripts/check.py` le vérifie avant chaque publication).

Skills du dépôt (`.claude/skills/`) :

| Skill | Rôle | Copie chez Lucien |
|---|---|---|
| `/todo` | les 6 listes de travail | oui |
| `/journal` | les 5 journaux `suivi.md` | oui |
| `/budget` | `budget.md`, recalcul des sous-totaux et du récapitulatif | oui |
| `/faisceau` | schémas WireViz du faisceau (`electricite/`) | oui |
| `/fiche-fusion` | images des fiches consoles tirées des modèles Fusion 360 | non |

## Structure du dossier

```
README.md, CLAUDE.md
budget.md                         → budget par phase (cf. « Édition du budget »)
questions-en-suspens.md           → décisions et informations en attente (pas publié sur le site)

vehicule/                         → chaque phase : suivi.md (journal), taches.md (liste), photos/
  01-achat/                       → suivi de l'achat + photos
  02-preparation-export/          → préparation pour transport vers le Maroc
    pieces-a-acheter.md           → pièces à acquérir avant départ (FR ou atelier Maroc)
    taches.md                     → tâches avant départ
    fiche-interieur.md            → réfection intérieur / carrosserie (joints, sellerie, garnitures…)
  03-restauration-maroc/          → restauration sur place
    taches.md                     → tâches de restauration
    peinture.md                   → choix de la couleur de peinture (à décider)
  04-preparation-raid/            → préparation raid côté véhicule
    taches.md                     → tâches prep raid (post-atelier)
    deco-accessoires.md           → déco et gadgets
    dji-power-1000-mini.md        → fiche technique de la batterie DJI Power 1000 Mini (publiée, menu Fiches)
    jackery-explorer-1000-v2.md   → fiche technique de la batterie Jackery Explorer 1000 v2 (publiée, menu Fiches)
    electricite/                  → GÉNÉRÉ par electricite/generate.sh : pages et schémas/ (PNG, SVG,
                                    nomenclatures) du faisceau — ne pas éditer à la main
  fiches/                         → fiches techniques par modification/transformation
    <nom-modification>/           → un dossier par fiche
      fiche.md                    → documentation technique (source, pièces, étapes, notes)
      photos/                     → photos liées à cette modification

raid/
  crazy-dust-fiche.md             → tout sur le raid (cf. « Fiche raid Crazy Dust »)
  01-inscription/                 → démarches d'inscription au Crazy Dust
    taches.md                     → inscriptions / admin raid
  02-sponsoring/                  → sponsoring
    dossier-fr.md                 → dossier de sponsoring générique
    sponsors/<nom>/               → un dossier par sponsor approché (dossier publié, notes.md exclues du site)
    modele-orga/                  → modèle de dossier de l'organisateur (PDF, exclu du site)
    taches.md                     → démarches sponsoring (contacts, dossiers, relances)
  tenue-pilote/                   → tenue pilote (tenue.md, notes.md, photos/)
  03-photos-evenement/            → photos pendant le raid (futur ; dossier vide, pas versionné)

electricite/                      → faisceau électrique : sources WireViz (capot, habitacle, cables, gadgets),
                                    img/, generate.sh ; archive/ locale non versionnée

web/                              → sous-dossier du projet : site Zensical
                                    (config, venv, build, scripts, check.py)
                                    consomme vehicule/ et raid/ en lecture seule

.github/workflows/deploy.yml      → à chaque push sur main : check.py, build, publication GitHub Pages
.claude/skills/                   → skills du dépôt (cf. « Agents du projet »)

manuels/                          → LOCAL, non versionné, hors site : manuels et fiches constructeur en PDF, un
                                    sous-dossier par marque (batteries nomades, étude du 2026-12-16)

plans/                            → LOCAL, non versionné : études et plans de travail (format commun du skill etude-plan),
                                    journal.md, plans finis dans history/
```

## Listes de travail

6 fichiers de listes recensent les items ouverts par phase. Format checklist markdown (`- [ ] item` / `- [x] item`) sous un en-tête `## À faire` (la liste `prep-raid` sépare
`## Matériel à acheter` et `## Tâches`), avec sous-sections optionnelles `### <Catégorie>` (Sellerie, Mécanique, Carrosserie, etc.) quand une liste s'y prête. Un item terminé est coché et reste dans la liste — il n'est pas automatiquement déplacé. Un item abandonné ou
résolu autrement est barré (`- ~~[ ] item~~ — raison`).

| Code | Liste | Fichier |
|---|---|---|
| `pieces` | Pièces à acquérir avant départ (France ou atelier Maroc) | `vehicule/02-preparation-export/pieces-a-acheter.md` |
| `export` | Tâches avant départ Maroc | `vehicule/02-preparation-export/taches.md` |
| `resto` | Restauration au Maroc | `vehicule/03-restauration-maroc/taches.md` |
| `prep-raid` | Prep raid côté véhicule | `vehicule/04-preparation-raid/taches.md` |
| `inscription` | Inscriptions / admin raid | `raid/01-inscription/taches.md` |
| `sponsoring` | Sponsoring (contacts, dossiers, relances) | `raid/02-sponsoring/taches.md` |

Gestion via le skill `/todo` (cf. [`.claude/skills/todo/SKILL.md`](.claude/skills/todo/SKILL.md)) : add / remove / cocher / décocher / consulter.

## Journaux de suivi

5 fichiers `suivi.md` servent de journal chronologique par phase. Toujours ajouter **en haut** (entrée la plus récente en premier), jamais réécrire l'historique.

| Code | Journal | Fichier |
|---|---|---|
| `achat` | Achat du véhicule | `vehicule/01-achat/suivi.md` |
| `export` | Préparation export / transport Maroc | `vehicule/02-preparation-export/suivi.md` |
| `resto` | Restauration au Maroc | `vehicule/03-restauration-maroc/suivi.md` |
| `prep-raid` | Préparation raid — côté véhicule | `vehicule/04-preparation-raid/suivi.md` |
| `inscription` | Inscriptions / admin raid | `raid/01-inscription/suivi.md` |

Gestion via le skill `/journal` (cf. [`.claude/skills/journal/SKILL.md`](.claude/skills/journal/SKILL.md)) : ajouter, consulter, lister.

## Questions en suspens

Les décisions non encore prises, informations manquantes ou points à clarifier (toutes phases) sont centralisés dans :

→ [`questions-en-suspens.md`](questions-en-suspens.md)

La liste se tient à jour en temps réel, sans attendre de demande : toute question, décision non tranchée ou
information manquante qui apparaît dans une conversation y est ajoutée aussitôt, dans la section de sa phase ; une
question résolue est retirée de la liste (pas de case à cocher). Décision de DrZoid du 2026-12-14.

## Site web

Un site statique construit avec **Zensical** (successeur de MkDocs Material, mise en page `modern`) publie le projet
(suivi, listes, sponsoring). Bascule depuis MkDocs le 2026-12-16 ; l'ancien site MkDocs reste sur la branche
`archive/mkdocs`. Le sous-dossier `web/` regroupe ce qui concerne le site : config (`zensical.yml`), dépendances
(`requirements.txt`), venv (`.venv/`), build (`build/`), scripts. Le site consomme `vehicule/` et `raid/` **en lecture
seule** — ne jamais déplacer ou réécrire ces fichiers pour les besoins du site.

- **Construire ou prévisualiser : toujours `bash web/scripts/site.sh build` ou `… serve`**, jamais `zensical` seul.
  Zensical ne suit pas les dossiers en lien symbolique (`web/docs/vehicule`, `web/docs/raid`) : le script copie
  `web/docs/` dans `web/.stage/` en les résolvant, puis construit depuis cette copie. En `serve`, il relance Zensical,
  qui s'arrête quand la config ou un template change.
- **Look des pages** : `web/docs/assets/extra-modern.css` (palette sable, cuir, orange ; titres Cormorant ; galeries
  en grille, bandeaux de phase, frise des journaux, barres de progression, tableau de bord du budget, cartes des
  fiches, pied de page) et `web/docs/assets/extra-modern.js`, qui construit ces éléments dans le navigateur à partir
  des pages telles qu'elles sont écrites : les sources n'ont rien de particulier à contenir.
- **Vérifier avant de pousser : `python3 web/scripts/check.py`** (secrets, liens et images des pages, budget,
  journaux, listes, menu). Il tourne aussi dans le hook `pre-push`, le déploiement GitHub et `publish-403` ; une
  erreur bloque la publication, un avertissement non. `--external` teste en plus les liens vers d'autres sites.
- **Aperçu des liens** (Discord, réseaux sociaux) : balises `og:`/`twitter:` dans `web/overrides/main.html`, même
  titre, description et image sur toutes les pages. Une seule image, `web/docs/assets/og-card.jpg` (1200 × 630, plein
  cadre, moins de 600 Ko pour WhatsApp), refaite par `python3 web/scripts/make-share-card.py`. Jamais deux `og:image` :
  Discord les affiche toutes en galerie (constaté le 2026-12-16).
- **Galeries** : `web/docs/galeries/<phase>.md` listent les photos à la main (image + légende en italique) ; une
  nouvelle photo de phase à montrer s'y ajoute.
- `web/docs/fiches-techniques.md` : page des cartes de fiches (liste de liens, le script ajoute image et résumé lus
  dans chaque fiche). Une nouvelle fiche s'ajoute à cette liste **et** au menu de `zensical.yml`.

### Hero page d'accueil (différente du reste du site)

L'**accueil du site** (`web/docs/index.md`) n'est pas une page Markdown classique : c'est une **hero page scrollable**
rendue via un template HTML dédié `web/overrides/home.html`.

- Activation : `index.md` n'a qu'un front matter (`template: home.html`, `hide: navigation, toc`) — pas de contenu Markdown.
- Le template `home.html` **surcharge `{% block header %}` et `{% block tabs %}`** → le header du thème et ses
  onglets **ne sont PAS rendus** sur l'accueil. Un `.home-403-header` custom (fixed, transparent → orange opaque au
  scroll, logo en silhouette monochrome) prend leur place. Toutes les autres pages gardent le header du thème.
- Sections : hero (photo, compte à rebours, bouton, poussière animée) / projet en bref + chiffres clés / dernières
  nouvelles (lues dans les journaux par le navigateur) / pilotes / frise « du garage au désert » / partenaires /
  liens rapides. Le texte, les étapes et leurs statuts sont **écrits en dur** dans `home.html` : à tenir à jour quand
  une phase avance.
- Style : `web/docs/assets/extra.css` (préfixes `.home-403*`, chargé par l'accueil seul) et la fin de
  `extra-modern.css` ; interactions dans le `<script>` en bas de `home.html`.
- Photo hero : `web/docs/assets/ia-concept-01.png` (copie de `vehicule/04-preparation-raid/photos/ia-concept-01.png`).

**À garder en tête en éditant** : modifier le contenu de la hero = éditer `home.html` (pas `index.md`).

### Plans et briefs

`plans/` reste **en local** : ignoré par git, il ne part pas sur GitHub et a été retiré de tout l'historique le
2026-12-16, avec l'ancien dossier de briefs `prompts/` (supprimé). `web/scripts/check.py` refuse le push si un fichier
de `plans/` ou `prompts/` est versionné.

## Méthode de travail

- L'utilisateur dicte le rythme et le contenu : **ne jamais inventer d'étapes, de jalons ou de tâches**
- Le contenu est ajouté au fil de l'avancement réel du projet
- Les `suivi.md` sont des journaux de bord — **entrée la plus récente en haut**, sans réécrire l'historique
- Les `taches.md` / `pieces-a-acheter.md` sont des listes vivantes — items cochés restent en place
- Listes et journaux sont disjoints : ne pas écrire dans `suivi.md` automatiquement quand un item est coché
- Les photos restent dans le sous-dossier `photos/` de la phase concernée
- **Messages de commit en français** dans ce dépôt, pour tous les agents (Claude Code, Lucien…), au format
  `<zone>: <description>` (ex. `listes: console centrale cochée`, `budget: ajout de …`). Exception à la règle
  générale « tout en anglais » de l'utilisateur, décidée le 2026-12-14 ; le code (scripts, identifiants) reste en
  anglais.
- Les fiches techniques (`vehicule/fiches/<nom>/fiche.md`) documentent les modifications significatives : source, pièces, étapes, notes. Chaque fiche a son propre dossier avec un sous-dossier `photos/`. Le contenu des fiches provient exclusivement de sources réelles (retours d'expérience, forums, docs techniques) — ne rien inventer.

### Fiches existantes

| Fiche | Fichier | État |
|---|---|---|
| Remplacement dynamo → alternateur | `vehicule/fiches/dynamo-alternateur/fiche.md` | Complète |
| Aménagement galerie de toit | `vehicule/fiches/galerie-toit/fiche.md` | Commencée (dimensions, aménagement) |
| Faisceau accessoires / gadgets | `vehicule/fiches/faisceau-accessoires/fiche.md` | Commencée (principe, circuits) |
| Modification faisceau | `vehicule/fiches/faisceau-modification/fiche.md` | Rédigée (matériel, étapes) |
| Support coupe-circuit batterie | `vehicule/fiches/coupe-circuit/fiche.md` | Rédigée |
| Galerie de tableau de bord | `vehicule/fiches/galerie-tableau-de-bord/fiche.md` | Ébauche (principe, références) |
| Compresseur 12V DIY | `vehicule/fiches/compresseur-12v/fiche.md` | Rédigée, à compléter au fil de la conception |
| Éclairage — références ampoules | `vehicule/fiches/eclairage/fiche.md` | Références relevées |
| Consoles (haute + centrale, assemblage) | `vehicule/fiches/consoles/fiche.md` | Rédigée le 2026-12-15 |
| Console haute | `vehicule/fiches/console-haute/fiche.md` | Rédigée le 2026-12-15 |
| Console centrale | `vehicule/fiches/console-centrale/fiche.md` | Rédigée le 2026-12-15 |
| Tiroir électrique (tiroir de la console haute) | `vehicule/fiches/tiroir-electrique/fiche.md` | Réécrite le 2026-12-15 |

Les images des fiches consoles, console-haute, console-centrale et tiroir-electrique viennent du skill `/fiche-fusion`
(cf. [`.claude/skills/fiche-fusion/SKILL.md`](.claude/skills/fiche-fusion/SKILL.md)) : ne pas les retoucher à la main.

## Faisceau électrique

Les schémas WireViz du faisceau (repris de Volt, l'agent électricien d'openclaw, le 2026-12-14) sont dans
`electricite/` ; `electricite/generate.sh` régénère les images, nomenclatures et pages du site dans
`vehicule/04-preparation-raid/electricite/`. Règles de câblage et méthode : skill `/faisceau`
(cf. [`.claude/skills/faisceau/SKILL.md`](.claude/skills/faisceau/SKILL.md)).

## Édition du budget

- Fichier source : **`budget.md`** (racine du repo)
- `web/docs/budget.md` est un **symlink** vers `budget.md` — ne jamais l'éditer directement
- Après chaque modification, **recalculer obligatoirement** :
  - Les sous-totaux de la phase concernée (réel payé / prévisionnel)
  - Le récapitulatif global en bas de fichier (toutes phases + ligne TOTAL)
- Format montants : séparateur milliers = espace (`3 000`), décimales = point (`230.80`), inconnu = `-`
- Statuts : ✅ Payé · ✅ Reçu <date> · ✅ Offert · 💭 À acheter · 💭 À renseigner — pas de statut « Commandé » : DrZoid paie toujours à la commande, une
  pièce commandée est donc ✅ Payé (décision du 2026-12-14)
- Après édition : reconstruire le site (`bash web/scripts/site.sh build`) puis commit + push ; `check.py` (hook
  `pre-push`) refuse le push si un sous-total ou le récapitulatif ne tombe pas juste

Gestion via le skill `/budget` (cf. [`.claude/skills/budget/SKILL.md`](.claude/skills/budget/SKILL.md)) : ajouter un élément, mettre à jour, consulter — recalcul automatique des sous-totaux et du récap global.

## Informations véhicule

- **Modèle** : Peugeot 403 break
- **Année** : 1961 (1ère mise en circulation 12/1961)
- **Raid cible** : Crazy Dust 2027
- **Restauration** : au Maroc

## Fiche raid Crazy Dust

Toutes les informations compilées sur le raid (concept, étapes, tarifs, équipements, inclus/non inclus) sont dans :

→ [`raid/crazy-dust-fiche.md`](raid/crazy-dust-fiche.md)

Source : crazy-dust.com + owaka.com (édition 2026 relevée le 2026-05-25 ; édition 2027 — 14 au 21 novembre 2027 — relevée le 2026-12-14). Les données de l'édition 2026 restent dans la fiche comme référence. Les sections marquées `⚠️ à compléter` contiennent des placeholders — ne pas inventer de contenu, attendre confirmation de DrZoid ou de l'organisateur.
