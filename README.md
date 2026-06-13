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
