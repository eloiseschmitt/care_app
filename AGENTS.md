# AGENTS.md

## Contexte du projet

Ce projet est un POC d’application web mobile-first / PWA destinée à des intervenants réalisant des prestations chez des clients.

Objectif principal :

* permettre à un intervenant de remplir rapidement un compte rendu après une prestation ;
* détecter les situations normales, à surveiller ou urgentes ;
* envoyer éventuellement une alerte par e-mail ;
* conserver les données dans un back-office exploitable ;
* poser les bases d’un futur outil métier / mini-ERP.

Le projet doit rester simple, robuste et maintenable.

## Stack technique cible

* Python 3.12+
* Django
* SQLite en développement
* PostgreSQL possible plus tard
* Django Admin pour le back-office initial
* Django templates
* HTMX si nécessaire, mais pas de front-end complexe par défaut
* CSS simple, mobile-first
* PWA minimale : manifest, icônes, installation mobile, éventuellement service worker simple

Éviter React, Vue, Flutter ou une architecture SPA tant que le besoin n’est pas démontré.

## Principes généraux

Privilégier :

* la simplicité ;
* la lisibilité ;
* les choix standards Django ;
* peu de dépendances ;
* une architecture pragmatique ;
* du code testable ;
* des noms de variables, fonctions et classes en anglais ;
* une logique métier centralisée dans des services plutôt que dispersée dans les vues.

Ne pas sur-architecturer le POC.

## Architecture recommandée

Structure indicative :

```text
project/
  config/
    settings.py
    urls.py
  apps/
    clients/
    workers/
    interventions/
    reports/
    notifications/
  templates/
  static/
  tests/
```

Les apps peuvent être adaptées si le projet reste très petit.

Responsabilités possibles :

* `clients` : clients / bénéficiaires
* `workers` : intervenants
* `interventions` : prestations prévues ou réalisées
* `reports` : questionnaires / comptes rendus
* `notifications` : e-mails et alertes

## Règles de conception

### Modèles

Créer des modèles simples et explicites.

Exemples de concepts métier :

* `Client`
* `Worker`
* `Intervention`
* `InterventionReport`
* `AlertLevel`

Éviter les modèles génériques trop abstraits au démarrage.

### Services

Mettre la logique métier dans des services.

Exemples :

```text
reports/services.py
notifications/services.py
```

Exemples de logique à placer dans des services :

* création d’un compte rendu ;
* calcul du niveau d’alerte ;
* décision d’envoyer ou non un e-mail ;
* formatage du message d’alerte ;
* création d’un historique exploitable.

Éviter de mettre trop de logique dans :

* les vues ;
* les formulaires ;
* les modèles ;
* l’admin Django.

### Vues

Les vues doivent rester fines.

Elles peuvent :

* afficher un formulaire ;
* valider les données ;
* appeler un service ;
* rediriger vers une page de confirmation.

### Formulaires

Utiliser les formulaires Django pour le POC.

Le formulaire intervenant doit être mobile-first, rapide à remplir et tolérant aux erreurs.

Exemples de champs :

* prestation effectuée normalement ;
* personne en forme ;
* commentaire libre ;
* niveau de vigilance si nécessaire ;
* éventuellement photo ou pièce jointe plus tard, mais pas dans la première version sauf besoin explicite.

## PWA

La PWA doit rester minimale au départ.

Prévoir :

* `manifest.json`
* icônes
* couleur de thème
* page responsive mobile
* possibilité d’ajouter l’application à l’écran d’accueil

Ne pas implémenter de mode hors-ligne complexe dans le POC sauf demande explicite.

Le service worker doit rester simple ou absent au début si cela ajoute trop de complexité.

## Notifications e-mail

L’envoi d’e-mail doit être isolé dans une app ou un service dédié.

Ne jamais envoyer directement un e-mail depuis une vue.

Prévoir :

* un service d’envoi ;
* un template d’e-mail ;
* une configuration SMTP par variables d’environnement ;
* une stratégie claire pour éviter les doubles envois.

Pour le POC, l’envoi synchrone est acceptable.

Plus tard, envisager Celery uniquement si le besoin est réel.

## Sécurité et confidentialité

Les données peuvent concerner des personnes âgées ou vulnérables.

Appliquer dès le POC des règles minimales :

* accès authentifié pour les pages internes ;
* pas de données sensibles inutiles ;
* pas de commentaires médicaux structurés ;
* éviter les diagnostics ;
* historiser les remontées sans surcollecte ;
* ne pas exposer les données client dans des URLs publiques ;
* protéger les formulaires contre les accès non autorisés.

Les commentaires libres doivent être traités comme potentiellement sensibles.

## Authentification

Pour le POC :

* Django auth standard ;
* comptes intervenants simples ;
* accès admin réservé à l’équipe interne.

Éviter une authentification complexe tant que le besoin n’est pas validé.

Possibilité future :

* lien sécurisé par intervention ;
* magic link ;
* rôles plus fins.

## Qualité de code

Utiliser :

* ruff
* black
* mypy
* pytest ou unittest selon le style du projet
* pre-commit si utile
* GitHub Actions pour lancer les contrôles

Aucun warning évident ne doit être ignoré sans raison.

## Tests

Tester en priorité la logique métier.

Tests attendus :

* création d’un compte rendu normal ;
* création d’un compte rendu avec alerte ;
* calcul du niveau d’alerte ;
* déclenchement ou non d’un e-mail ;
* contenu minimal de l’e-mail ;
* permissions d’accès aux vues sensibles ;
* comportement du formulaire.

Éviter de surtester le framework Django lui-même.

## Variables d’environnement

Utiliser des variables d’environnement pour :

```text
SECRET_KEY
DEBUG
ALLOWED_HOSTS
DATABASE_URL
EMAIL_HOST
EMAIL_PORT
EMAIL_HOST_USER
EMAIL_HOST_PASSWORD
DEFAULT_FROM_EMAIL
ALERT_RECIPIENT_EMAIL
```

Ne jamais commiter de secret.

## UI / UX

L’interface intervenant doit être :

* très lisible sur mobile ;
* rapide à remplir ;
* utilisable avec peu de texte ;
* accessible ;
* compatible avec des personnes peu techniques.

Éviter les écrans chargés.

Préférer :

* gros boutons ;
* choix oui/non clairs ;
* page de confirmation ;
* message d’erreur compréhensible ;
* peu de champs obligatoires.

## Back-office

Utiliser Django Admin au départ.

Configurer :

* filtres par date ;
* filtres par niveau d’alerte ;
* recherche par client ;
* recherche par intervenant ;
* affichage clair des commentaires ;
* export CSV si utile.

Ne pas développer un back-office custom tant que Django Admin suffit.

## Données et export

Prévoir dès le départ une structure permettant :

* historique par client ;
* historique par intervenant ;
* export CSV ;
* analyse des alertes ;
* suivi des prestations à surveiller.

## Ce qu’il ne faut pas faire sans validation

Ne pas ajouter sans raison :

* React ;
* Vue ;
* Flutter ;
* une API REST complète ;
* Celery ;
* Docker complexe ;
* Kubernetes ;
* microservices ;
* architecture événementielle ;
* gestion RH avancée ;
* planning complet ;
* facturation ;
* paiement ;
* synchronisation ERP complexe.

Ces sujets peuvent venir plus tard, après validation du besoin.

## Style de code

* Variables en anglais.
* Fonctions courtes.
* Noms explicites.
* Typage progressif mais sérieux.
* Pas de logique métier cachée dans les templates.
* Pas de duplication inutile.
* Pas d’optimisation prématurée.

## Objectif de la première version

La première version doit permettre :

1. de créer des clients ;
2. de créer des intervenants ;
3. de créer ou sélectionner une prestation ;
4. de remplir un questionnaire depuis mobile ;
5. d’enregistrer le compte rendu ;
6. d’envoyer un e-mail si une alerte est détectée ;
7. de consulter les comptes rendus dans Django Admin.

Tout le reste est secondaire.

## Priorité produit

Toujours privilégier une version utilisable rapidement par quelques vrais utilisateurs plutôt qu’un système complet mais non testé sur le terrain.

Le POC doit répondre à cette question :

> Est-ce que les intervenants remplissent réellement ce formulaire après prestation, et est-ce que les remontées sont utiles pour piloter la qualité de service ?

# Commit Rules

After completing a modification, always propose a git commit message following Conventional Commits.

Format:

<type>: short summary

Optional body:
- explain why the change was made
- summarize important implementation details
- mention limitations if relevant

Allowed commit types:
- feat
- fix
- refactor
- test
- docs
- chore

Examples:

feat: add CSV export for invoices

fix: handle missing user profile in dashboard view

refactor: simplify invoice generation flow

Keep commit titles concise and descriptive.

Avoid:
- vague messages
- overly long titles
- generic commits like "update code"

# README.md
Feel free to update th