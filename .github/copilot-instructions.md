# Copilot Instructions — Projet Peugeot 403 Break / Crazy Dust 2027

## Contexte

Préparation à la participation au raid **Crazy Dust** (édition 2027) à bord d'une **Peugeot 403 break**.

Le projet couvre deux axes :
1. **Le véhicule** — achat, préparation export, restauration au Maroc, préparation raid
2. **Le raid** — inscription, logistique, sponsoring éventuel

Documentation principale en **français**. Sections sponsoring bilingues (FR + EN).

> Pour le contexte complet, la méthode de travail et les règles détaillées, lire [`CLAUDE.md`](../CLAUDE.md) à la racine du repo.

---

## Structure du repo

```
vehicule/
  01-achat/                     → journal achat + photos
  02-preparation-export/        → pièces à acquérir, tâches avant départ Maroc
  03-restauration-maroc/        → tâches de restauration
  04-preparation-raid/          → tâches préparation raid (post-atelier)
  fiches/                       → fiches techniques par modification
    <nom-modification>/
      fiche.md                  → doc technique (source, pièces, étapes, notes)
      photos/

raid/
  01-inscription/               → tâches + journal inscription (`suivi.md`)
  02-sponsoring/                → tâches sponsoring
  03-photos-evenement/          → photos pendant le raid (futur)
  crazy-dust-fiche.md           → toutes les infos compilées sur le raid

web/                            → site MkDocs Material (lecture seule sur vehicule/ et raid/)
  docs/index.md                 → accueil = HERO PAGE (front matter only, template: home.html)
  overrides/home.html           → template hero (5 sections, header custom, JS scroll)
  overrides/main.html           → surcharges Material pour les autres pages doc

prompts/
  0_MKDOCS_PLAN.md             → brief d'implémentation MkDocs phase 1
  1_MKDOCS_HOMEPAGE_PLAN.md    → plan homepage hero page (implémenté)

questions-en-suspens.md         → décisions en attente, infos manquantes (tenue à jour en temps réel :
                                  ajout dès qu'une question apparaît, retrait quand elle est résolue)

Journaux de suivi (`suivi.md`) :

| Code | Fichier |
|---|---|
| `achat` | `vehicule/01-achat/suivi.md` |
| `export` | `vehicule/02-preparation-export/suivi.md` |
| `resto` | `vehicule/03-restauration-maroc/suivi.md` |
| `prep-raid` | `vehicule/04-preparation-raid/suivi.md` |
| `inscription` | `raid/01-inscription/suivi.md` |
```

---

## Règles essentielles

- **Ne jamais inventer** d'étapes, tâches, décisions ou informations techniques
- `suivi.md` = journal chronologique — toujours **ajouter en haut** (entrée la plus récente en premier), ne jamais réécrire
- `taches.md` = liste vivante — items cochés **restent en place**
- Ne pas écrire dans `suivi.md` automatiquement quand un item est coché
- Fiches techniques (`vehicule/fiches/`) : contenu issu exclusivement de sources réelles
- **Messages de commit en français** (`<zone>: <description>`), exception à la règle générale « tout en anglais », décidée le 2026-12-14 ; le code reste en anglais
- Les sections `⚠️ à compléter` dans les fichiers sont des placeholders — ne pas les remplir sans instruction explicite
- **Accueil du site = hero page custom** : `web/docs/index.md` est un front matter only (`template: home.html`). Le contenu hero est dans `web/overrides/home.html` (template Jinja). Le header Material est désactivé sur cette page uniquement (blocs `header` + `tabs` surchargés à vide → header custom `.home-403-header` à la place). Les autres pages doc gardent le header Material standard. Pour modifier l'accueil, éditer `home.html` (pas `index.md`).

---

## Infos raid Crazy Dust

Toutes les informations disponibles sur le raid sont dans [`raid/crazy-dust-fiche.md`](../raid/crazy-dust-fiche.md) :
concept, étapes et tarifs des éditions 2026 et 2027, inclus/non inclus, équipements requis, hébergement.

Source : crazy-dust.com + owaka.com (édition 2026 relevée le 2026-05-25, édition 2027 le 2026-12-14).  
Édition visée : **2027, du 14 au 21 novembre 2027**.

---

## Véhicule

- **Modèle** : Peugeot 403 break
- **Statut** : en cours d'achat (réservé, pas encore livré — au 2026-05-25)
- **Restauration** : au Maroc
- **Raid cible** : Crazy Dust 2027
