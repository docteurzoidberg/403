---
name: fiche-fusion
description: Refait les images des fiches techniques tirées des modèles Fusion 360 des consoles (vues d'ensemble, détails, plans cotés, vues éclatées) à partir de la scène Blender dédiée aux fiches, et remet cette scène à jour depuis Fusion quand l'assemblage des consoles change. Utiliser quand l'utilisateur demande de refaire, ajouter, retirer ou corriger une image d'une fiche consoles, console-haute, console-centrale ou tiroir-electrique, de changer une couleur, une caméra ou un écartement d'éclatée, ou de reporter une nouvelle version de console-assemblage dans les images.
---

# /fiche-fusion — images des fiches depuis la scène Blender

Les images des fiches `consoles`, `console-haute`, `console-centrale` et `tiroir-electrique` sortent toutes d'**une
scène Blender dédiée aux rendus des fiches**, copie de l'assemblage Fusion `console-assemblage` (les deux consoles en
place). **Fusion ne sert qu'à remettre la scène à jour, à la demande**, quand l'assemblage change. Décisions de DrZoid
du 2026-12-15 (plan `plans/plan-consoles-docs.md`).

Ce skill est pour Claude Code chez DrZoid (Fusion, Blender et la scène sont sur son poste). Les images et les
`rendus.json` sont versionnés ; la scène, ses textures et les fichiers de travail ne le sont pas.

## Où sont les choses

| Quoi | Où |
|---|---|
| Vues de chaque fiche | `vehicule/fiches/<fiche>/rendus.json` |
| Réglages de la scène (couleurs, exclusions, autocollants, relief) | clé `scene` de `vehicule/fiches/consoles/rendus.json` |
| Images produites | `vehicule/fiches/<fiche>/photos/` (PNG 1600 × 1200, fond blanc) |
| Scène Blender, textures, rendus bruts | chemin de la scène dans `local.json` (à côté de ce fichier, **non versionné**) ; `textures/`, `render/` et `export.json` à côté du `.blend` |
| Scripts | `scripts/` (code en anglais) |

`local.json` : `{"scene": "<chemin WSL du .blend>"}`. Chez DrZoid, la scène est dans le dossier `console-assemblage`
de son répertoire `403`.

## Lancer Blender

WSL ne peut pas lancer de programme Windows sur ce poste (interop en panne). Blender se lance **par son MCP** : les
commandes ci-dessous affichent un bout de code Python à passer tel quel à `mcp__blender__execute_blender_code` (Blender
ouvert par DrZoid, add-on MCP actif). Il démarre un Blender d'arrière-plan dont le journal se termine par
`Blender quit`. **Jamais de lancement par Fusion** (refusé par DrZoid). Le rendu n'enregistre pas la scène.

## Refaire des images

Depuis la racine du dépôt :

```bash
PY=python3   # un Python avec Pillow et numpy (chez DrZoid : le .venv de son répertoire 403)
$PY .claude/skills/fiche-fusion/scripts/rendus.py prepare vehicule/fiches/console-haute [--only rendu-eclate.png]
# → passer le code affiché au MCP de Blender, attendre « Blender quit » dans render/render.log
$PY .claude/skills/fiche-fusion/scripts/rendus.py finish vehicule/fiches/console-haute [--only rendu-eclate.png]
```

Plusieurs fiches dans une même commande : un seul Blender pour tout. Compter ~80 s par vue sur le processeur (pas de
GPU utilisable) : les 26 vues des quatre fiches prennent ~30 min. `--samples 32` pour un essai.

Puis **regarder chaque image** (cadrage, pièces manquantes, couleurs) avant de la montrer à DrZoid ; il valide.

## Mettre la scène à jour depuis Fusion (à la demande)

Seulement quand `console-assemblage` ou une console a changé, et quand DrZoid le demande.

1. DrZoid ouvre `console-assemblage` dans Fusion (charger le skill `fusion360`). Le script d'export est en lecture
   seule et ne change pas le document actif s'il l'est déjà.
2. `$PY .claude/skills/fiche-fusion/scripts/scene.py export` : STL de tous les corps visibles + `manifest.json`
   (chemins d'occurrence, matrices, apparences, versions des documents), ~2 min, dans le Temp Windows.
3. `$PY .claude/skills/fiche-fusion/scripts/scene.py build vehicule/fiches/consoles`, puis passer le code affiché au MCP
   de Blender ; la scène est reconstruite et enregistrée (~1 min).
4. Ouvrir la scène dans Blender pour contrôle (DrZoid), puis refaire **toutes** les images : les légendes portent les
   versions des documents.

Textures attendues dans `textures/` : `grain_de_riz.png` (`scripts/grain_de_riz.py textures/grain_de_riz.png`, relief
des tôles « grain de riz », dimensions estimées d'une tôle 5 barres), `etiquette_nos.png` et `logo_nos.png`
(autocollants de l'extincteur, tirés de la photo du vrai extincteur dans le sous-projet `console-centrale`).

## Format de `rendus.json`

- En tête : `fiche`, `document` (document Fusion de la fiche : les chemins des vues sont relatifs à lui ;
  `console-assemblage` = chemins complets), `image` (`width`, `height`, `oversample`, `margin`), `show_only` par
  défaut (ex. `tiroir:1` pour la fiche du tiroir).
- `views[]` : `file` (`photos/…`), `caption` (`{version}` remplacé à l'intégration), puis selon le genre :
  - vue (défaut) : `camera` = `{projection, direction, up, fit: "all" | [chemins], margin}` ou
    `{eye, target, up, fov}` en mm ; `show_only`, `move: [{occurrence, translate}]` ;
  - `kind: "plan"` : `panels[]` de `{name, title, camera (orthographique, direction d'axe), cotes[]}` ; une cote =
    `{of, axis, label}` (encombrement d'une occurrence) ou `{from: [chemin, "min|max"], to: [...], axis, label}` ;
  - `kind: "exploded"` : `groups[]` de `{name, paths, offset}` (mm, la plus longue correspondance de chemin gagne),
    `camera {direction, margin}`.
- Un chemin désigne une occurrence et tout ce qu'elle contient (`tiroir:1` = le tiroir et ses composants).

## Pièges vérifiés

- **Cotes** : mesurées sur les maillages (sommets des pièces visibles, autocollants exclus). Identiques aux boîtes
  Fusion sur les pièces planes ; plus justes sur les surfaces courbes (la boîte englobante de Fusion n'y est pas
  serrée : extincteur 298,9 contre ~301). Arrondi au dixième après arrondi au millième, demi vers le haut. Ne jamais
  saisir une cote à la main : elle vient du modèle.
- **Corps des composants externes** (interrupteurs, platine USB, visserie) : exportés en coordonnées de leur
  composant ; le manifeste donne la matrice de l'occurrence.
- **Apparences** : celle posée sur l'occurrence propre d'un corps l'emporte (poussoir rouge) ; Fusion répète celle
  d'un parent sur toutes les occurrences filles, ignorée quand elle est identique à celle du parent.
- **Chemins** : construits par les noms d'occurrence ; `fullPathName` de Fusion utilise « + », présent dans
  « ABC POWDER FIRE EXTINGUISHER + BRACKET ».
- **Décalcomanies Fusion** non exportées : autocollants recréés (`blender_decals.py`, clé `decals`).
- **Enveloppes** (course du bouton de l'extincteur) : pas des pièces, exclues (clé `exclude`).
- Les deux consoles sont placées dans l'assemblage par simple translation : les directions de caméra des fiches
  console-haute et console-centrale valent dans la scène. À revérifier si une rotation apparaît.

## Ce qui ne se fait pas ici

- Modifier un modèle Fusion, enregistrer un document Fusion (sauf accord de DrZoid).
- Écrire un chemin local, un nom d'utilisateur ou un identifiant dans un fichier versionné (dépôt public).
- Les photos de réalisation : c'est Lucien qui les classe (procédure à part).
