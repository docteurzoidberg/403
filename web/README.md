# web/ — Site Zensical

Sous-dossier qui regroupe ce qui concerne le site statique du projet : config (`zensical.yml`), dépendances, venv,
scripts, et le build (`build/`). Le contenu source reste à la racine (`README.md`, `vehicule/`, `raid/`,
`budget.md`) et est accessible via des symlinks dans `docs/`.

Le site est passé de MkDocs Material à Zensical le 2026-12-16 ; l'ancienne version reste sur la branche
`archive/mkdocs`.

## Stack

- [Zensical](https://zensical.org/) (par l'équipe de Material for MkDocs), mise en page `modern`
- Galeries : visionneuse glightbox intégrée à Zensical
- Python 3.10+ (testé sur 3.12)

## Premier lancement

```bash
cd web
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
scripts/setup-hooks.sh          # installe le hook git pre-push
```

## Travailler en local

Toujours passer par `scripts/site.sh` : Zensical ne suit pas les dossiers en lien symbolique, le script copie
`docs/` dans `.stage/` en les résolvant avant de construire.

```bash
bash web/scripts/site.sh serve -a localhost:8403   # aperçu, reconstruit à chaque modification
bash web/scripts/site.sh build                     # site dans web/build/
```

En `serve`, le script relance Zensical quand il s'arrête (il le fait quand la config ou un template change).

## Vérification du contenu

`scripts/check.py` (Python seul, sans le venv) vérifie le dépôt avant publication :

- **bloque** : secrets (identifiant Discord, jeton, clé, adresse IP locale, chemin `/home/…`), fichier versionné
  dans `plans/` ou `prompts/` (ils restent en local), lien ou image cassé dans une page du site (fichier absent,
  dossier sans page, fichier exclu du site, ancre `#…` absente), budget faux (montant, statut, sous-totaux,
  récapitulatif) ;
- **prévient** : entrée de journal sans date ou mal rangée, item de liste sans case, page publiée hors du menu.

```bash
python3 web/scripts/check.py              # fichiers sur le disque
python3 web/scripts/check.py --rev HEAD   # fichiers du dernier commit
python3 web/scripts/check.py --external   # teste aussi les liens vers d'autres sites (avertissements)
```

Il tourne dans le hook `pre-push`, dans le déploiement GitHub et dans `publish-403` (Lucien).

## Hook git `pre-push`

Installé par `scripts/setup-hooks.sh` (symlink vers `web/scripts/hooks/pre-push`).
Avant chaque `git push`, le hook lance `check.py` sur chaque commit poussé, puis construit le site, et **refuse le push** si l'un des deux échoue. Le venv doit exister
sous `web/.venv/`.

## Déploiement

`.github/workflows/deploy.yml` : à chaque push sur `main`, GitHub Actions installe `requirements.txt`, lance
`scripts/check.py` puis `scripts/site.sh build` et publie `web/build/` sur la branche `gh-pages` (GitHub Pages).

## Structure

```
web/
├── zensical.yml        → config : thème, palette, menu, extensions, exclusions
├── requirements.txt    → dépendance pinnée (zensical)
├── overrides/          → templates : home.html (accueil), main.html
├── .venv/              → gitignored
├── .stage/             → gitignored, copie de docs/ avec les symlinks résolus
├── build/              → gitignored, sortie du build
├── docs/
│   ├── index.md        → accueil (template home.html)
│   ├── vehicule/       → symlink → ../../vehicule
│   ├── raid/           → symlink → ../../raid
│   ├── budget.md       → symlink → ../../budget.md
│   ├── fiches-techniques.md → cartes des fiches
│   ├── galeries/       → pages galerie photos par phase véhicule
│   └── assets/         → logo, favicon, photo du hero,
│                         extra.css (accueil), extra-modern.css et .js (toutes les pages)
└── scripts/
    ├── site.sh         → build / serve
    ├── check.py        → vérification du contenu avant publication
    ├── make-share-card.py → images d'aperçu des liens (assets/og-card.png et og-card-square.jpg)
    ├── setup-hooks.sh  → installe les hooks git (idempotent)
    └── hooks/
        └── pre-push    → build, bloque le push si KO
```

## Exclusions du site

Définies dans `zensical.yml` (clé `exclude_docs`) :
- `raid/02-sponsoring/sponsors/*/notes.md` — notes internes sponsors
- `raid/02-sponsoring/modele-orga/**` — modèles de référence

Le contenu sensible (`questions-en-suspens.md`, etc.) reste à la racine du repo mais n'est pas exposé sur le site car
il n'est pas dans `web/docs/`.
