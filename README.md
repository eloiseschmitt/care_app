# Care App

## Objectif du POC

Care App est un POC Django mobile-first destiné à des intervenants qui réalisent
des prestations chez des clients.

L'objectif est de valider rapidement un flux simple :

- un intervenant consulte ses interventions ;
- il remplit un compte rendu après intervention ;
- l'application calcule un niveau d'alerte ;
- un email peut être envoyé si la situation est à surveiller ou urgente ;
- les données restent consultables dans Django Admin.

Le POC privilégie la simplicité, Django standard et un back-office exploitable
rapidement.

## Stack technique

- Python 3.12+
- uv
- Django 5.2 LTS
- SQLite en développement
- Django templates
- Django forms
- Django Admin
- pytest-django
- ruff
- mypy progressif
- PWA minimale

## Installation avec uv

Depuis la racine du projet :

```bash
uv sync
```

Créer la base de données locale :

```bash
uv run python manage.py migrate
```

## Lancement local

```bash
uv run python manage.py runserver
```

L'application est disponible sur :

```text
http://127.0.0.1:8000/
```

La page d'accueil redirige vers l'espace intervenant `/app/`.

## Création d'un superuser

Le superuser sert uniquement au back-office Django Admin :

```bash
uv run python manage.py createsuperuser
```

L'admin est disponible sur :

```text
http://127.0.0.1:8000/admin/
```

## Génération des données de démo

La commande suivante crée des clients, intervenants et interventions de test :

```bash
uv run python manage.py seed_demo_data
```

Elle crée notamment :

- 2 clients ;
- 2 utilisateurs intervenants ;
- 2 workers actifs ;
- 4 interventions pour aujourd'hui ;
- 2 interventions passées sans compte rendu.

La commande est idempotente autant que possible : la relancer ne duplique pas les
données de démo existantes.

Comptes intervenants de démo :

```text
aide1@example.com
aide2@example.com
```

Mot de passe :

```text
DemoPass123!
```

## Accès intervenant

Pages principales :

```text
/accounts/login/
/accounts/signup/
/accounts/logout/
/app/
```

Un intervenant peut créer un compte depuis :

```text
/accounts/signup/
```

Ce workflow crée :

- un `User` Django non-staff et non-superuser ;
- un `Worker` actif associé ;
- une session connectée ;
- une redirection vers `/app/`.

L'espace `/app/` affiche :

- les interventions du jour sans compte rendu ;
- les interventions passées sans compte rendu ;
- un bouton `Remplir le compte rendu` pour chaque intervention éligible.

Un utilisateur connecté sans `Worker` actif reçoit un accès refusé sur `/app/`.

## Accès admin

Django Admin sert de back-office initial :

```text
/admin/
```

Il permet de gérer :

- les clients ;
- les workers ;
- les interventions ;
- les comptes rendus ;
- les niveaux d'alerte ;
- les dates d'envoi d'email.

Les comptes créés via `/accounts/signup/` ne sont jamais staff ni superuser et
ne peuvent pas accéder à Django Admin.

## Fonctionnement de la PWA

La PWA est volontairement minimale pour le POC. Elle permet l'ajout à l'écran
d'accueil du téléphone.

Elle inclut :

- un manifest sur `/manifest.json` ;
- un `start_url` vers `/app/` ;
- `display: standalone` ;
- un `theme-color` ;
- des icônes placeholders ;
- des meta tags mobiles dans le template de base.

Il n'y a pas de service worker pour le moment. Ce choix évite de mettre en cache
des pages ou des formulaires POST de façon risquée.

### Tester sur Android

1. Lancer le serveur Django.
2. Ouvrir l'application dans Chrome sur le téléphone.
3. Se connecter ou créer un compte intervenant.
4. Ouvrir le menu Chrome.
5. Choisir `Ajouter à l'écran d'accueil` ou `Installer l'application`.
6. Lancer l'application depuis l'icône créée et vérifier qu'elle démarre sur `/app/`.

En développement local, le téléphone doit pouvoir joindre la machine de
développement. Utiliser l'adresse IP locale de l'ordinateur et ajouter cette
adresse dans `ALLOWED_HOSTS` si nécessaire.

### Tester sur iPhone

1. Ouvrir l'application dans Safari sur l'iPhone.
2. Se connecter ou créer un compte intervenant.
3. Toucher le bouton de partage.
4. Choisir `Sur l'écran d'accueil`.
5. Valider l'ajout.
6. Lancer l'application depuis l'icône créée et vérifier qu'elle démarre sur `/app/`.

Sur iOS, l'installation PWA doit être faite depuis Safari.

## Fonctionnement des emails

Un email d'alerte est envoyé uniquement pour les comptes rendus dont le niveau
d'alerte est :

- `WATCH` ;
- `URGENT`.

Aucun email n'est envoyé pour `NORMAL`.

Le destinataire est configuré avec :

```bash
ALERT_RECIPIENT_EMAIL=team@example.com
```

En développement, le backend email par défaut affiche les emails en console :

```bash
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

Variables utiles :

```bash
EMAIL_HOST=
EMAIL_PORT=587
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
DEFAULT_FROM_EMAIL=alerts@example.com
ALERT_RECIPIENT_EMAIL=
```

Le contenu texte de l'email est isolé dans :

```text
templates/notifications/intervention_report_alert.txt
```

Après un envoi réussi, le champ `email_sent_at` du compte rendu est renseigné.

## Commandes de test et qualité

Tests :

```bash
uv run pytest
```

Lint :

```bash
uv run ruff check .
```

Formatage :

```bash
uv run ruff format .
```

Typage progressif :

```bash
uv run mypy .
```

Commandes Django utiles :

```bash
uv run python manage.py makemigrations
uv run python manage.py migrate
uv run python manage.py runserver
uv run python manage.py createsuperuser
uv run python manage.py seed_demo_data
```

## Variables d'environnement principales

```bash
SECRET_KEY=change-me
DEBUG=true
ALLOWED_HOSTS=localhost,127.0.0.1
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
EMAIL_HOST=
EMAIL_PORT=587
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
DEFAULT_FROM_EMAIL=alerts@example.com
ALERT_RECIPIENT_EMAIL=
```
