# Care App

POC Django mobile-first / PWA pour permettre à un intervenant de remplir rapidement un compte rendu après une prestation chez un client.

## Stack

- Python 3.12+
- uv
- Django 5.2 LTS
- SQLite en développement
- Django templates et Django forms
- Django Admin pour le back-office

## Installation

```bash
uv sync
```

## Base de données

```bash
uv run python manage.py migrate
uv run python manage.py createsuperuser
```

## Lancement

```bash
uv run python manage.py runserver
```

L'application est ensuite disponible sur http://127.0.0.1:8000/.

## Installation mobile PWA

La PWA minimale permet l'ajout à l'écran d'accueil. Elle utilise :

- un manifest sur `/manifest.json` ;
- un `start_url` vers `/app/` ;
- un affichage `standalone` ;
- des icônes placeholders ;
- les meta tags mobiles dans le template de base.

Il n'y a pas de service worker pour le moment, donc pas de mode hors-ligne. Ce choix évite de
mettre en cache des pages ou formulaires POST de façon risquée pendant le POC.

### Tester sur Android

1. Lancer le serveur Django.
2. Ouvrir l'application dans Chrome sur le téléphone.
3. Se connecter ou créer un compte intervenant.
4. Ouvrir le menu Chrome.
5. Choisir `Ajouter à l'écran d'accueil` ou `Installer l'application`.
6. Lancer l'application depuis l'icône créée et vérifier qu'elle démarre sur `/app/`.

En développement local, le téléphone doit pouvoir joindre la machine de développement. Utiliser
l'adresse IP locale de l'ordinateur et ajouter cette adresse dans `ALLOWED_HOSTS` si nécessaire.

### Tester sur iPhone

1. Ouvrir l'application dans Safari sur l'iPhone.
2. Se connecter ou créer un compte intervenant.
3. Toucher le bouton de partage.
4. Choisir `Sur l'écran d'accueil`.
5. Valider l'ajout.
6. Lancer l'application depuis l'icône créée et vérifier qu'elle démarre sur `/app/`.

Sur iOS, l'installation PWA doit être faite depuis Safari.

## Commandes utiles

```bash
uv run python manage.py makemigrations
uv run python manage.py migrate
uv run python manage.py runserver
uv run python manage.py createsuperuser
uv run pytest
uv run ruff check .
uv run black --check .
uv run mypy .
```

## Variables d'environnement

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

En développement, l'e-mail est affiché en console par défaut. Un e-mail d'alerte est envoyé uniquement si `ALERT_RECIPIENT_EMAIL` est configuré.

## Modèle fonctionnel

- créer des clients dans Django Admin ;
- créer des utilisateurs Django, puis les rattacher à des intervenants ;
- créer des prestations ;
- laisser l'intervenant remplir un compte rendu mobile ;
- consulter les comptes rendus et niveaux d'alerte dans Django Admin.
