# Rapport de Réalisation – Projet DevOps

**Sujet choisi :** Locust – Réalisation de tests de performance et de charge  
**Application support :** Application API REST développée avec FastAPI  
**Dépôt GitHub :** `[À compléter : lien vers votre dépôt GitHub]`  
**Auteur :** `[Votre Nom / Prénom]`  
**Date :** Décembre 2026  

---

## 1. Présentation de la technologie et de son utilité

### 1.1 Qu'est-ce que Locust ?
**Locust** est un outil open source de tests de performance et de charge (*load testing*) écrit en **Python**. Contrairement aux outils traditionnels basés sur des fichiers XML ou des interfaces lourdes (comme JMeter), les scénarios de test dans Locust sont définis directement sous forme de code Python simple et lisible.

### 1.2 Fonctionnement et architecture
Locust repose sur une architecture asynchrone événementielle (basée sur `gevent`), permettant de simuler des milliers d'utilisateurs simultanés sur une seule machine avec une faible consommation de ressources.

Il supporte également un **mode distribué** composé de deux types de nœuds :
- **Master (`locust-master`) :** coordonne les tests, collecte les statistiques des workers et expose l'interface Web de monitoring (`http://localhost:8089`).
- **Workers (`locust-worker`) :** exécutent les requêtes HTTP vers l'application cible et remontent les métriques au master.

### 1.3 Utilité dans une démarche DevOps
Dans un cycle DevOps, les tests de performance ne doivent pas être exécutés uniquement en fin de projet. Locust permet de :
1. **Détecter les goulots d'étranglement** (latence p95/p99, erreurs sous forte charge, saturation CPU/mémoire) avant la mise en production.
2. **Versionner les tests avec le code** (*Performance Testing as Code*) dans le même dépôt Git.
3. **Automatiser la validation dans la CI/CD** grâce au mode *headless* (sans interface graphique), capable d'échouer le pipeline si le taux d'erreur dépasse un seuil défini.

---

## 2. Installation et configuration des outils

### 2.1 Prérequis et pile technique
- **Python 3.10 / 3.12** et **FastAPI** (application cible)
- **Pytest** et **HTTPX** (tests unitaires et fonctionnels)
- **Docker** et **Docker Compose** (conteneurisation et architecture distribuée)
- **Locust** (`locustio/locust` en conteneur Docker, ou via `pip install -r requirements-locust.txt` en local)
- **GitHub Actions** (intégration continue)

### 2.2 Architecture mise en place

```text
+-------------------+       HTTP        +-----------------------+
|   locust-master   | <---------------> |   locust-worker (x2)  |
|  (Web UI :8089)   |   Master/Worker   |  Génération de charge |
+-------------------+                   +-----------+-----------+
                                                    |
                                                    | Requêtes HTTP (:80)
                                                    v
                                        +-----------------------+
                                        |     fastapi-app       |
                                        |  (Conteneur :8000)    |
                                        +-----------------------+
```

### 2.3 Fichiers de dépendances
- `requirements.txt` : contient les dépendances de l'application FastAPI (`fastapi[standard]`, `pytest`, `httpx`).
- `requirements-locust.txt` : isole `locust` pour les exécutions locales sans alourdir l'image Docker Alpine de l'application.

> `[À insérer : Capture d'écran de la structure du projet dans l'éditeur ou via la commande ls / tree]`

---

## 3. Mise en œuvre pratique

### 3.1 Application de référence FastAPI (`main.py`)
L'application FastAPI utilisée comme cible expose les routes suivantes :
- `GET /` : message d'accueil.
- `GET /addition?a=...&b=...` : addition de deux entiers.
- `POST /multiply` : multiplication de deux entiers via un corps JSON (`MultiplyRequest`).
- `POST /divide` : division de deux entiers (`MultiplyRequest`).
- `GET /greeting?name=...` : retourne un message personnalisé ainsi que le `hostname` et l'adresse IP du conteneur.
- `PUT /update/{id}` : mise à jour simulée d'un élément (`UpdateItem`).
- `DELETE /remove/{id}` : suppression d'un élément dans la liste en mémoire.
- `GET /secure` : endpoint protégé par l'en-tête HTTP `api-key` (`mysecretkey`, sinon retourne `401 Unauthorized`).

### 3.2 Scénarios de charge Locust (`locustfile.py`)
Nous avons implémenté la classe `FastAPIUser(HttpUser)` avec un temps d'attente réaliste entre chaque action (`wait_time = between(0.5, 2.0)` secondes) et des tâches pondérées (`@task`) couvrant l'ensemble des endpoints :

- `get_root` (poids 3) : appels vers `/`.
- `get_addition` (poids 2) : appels avec paramètres aléatoires regroupés sous le nom `/addition`.
- `post_multiply` (poids 2) : requêtes `POST /multiply` avec des entiers aléatoires.
- `post_divide` (poids 2) : requêtes `POST /divide` avec dénominateur `b >= 1` pour éviter la division par zéro.
- `get_greeting` (poids 2) : appels vers `/greeting`.
- `put_update_item` (poids 1) et `delete_remove_item` (poids 1) : opérations de modification/suppression sur `/update/[id]` et `/remove/[id]`.
- `get_secure_authorized` (poids 2) : accès autorisé avec la clé valide (`200 OK`).
- `get_secure_unauthorized` (poids 1) : test négatif utilisant `catch_response=True` pour valider que le serveur renvoie bien `401 Unauthorized`.

### 3.3 Orchestration distribuée avec Docker Compose (`docker-compose.yml`)
Le fichier `docker-compose.yml` déploie trois services :
1. `fastapi` : construit depuis le `Dockerfile` (`python:3.10-alpine`) et exposé sur le port `8000`.
2. `locust-master` : image `locustio/locust`, exposée sur le port `8089`, ciblant `http://fastapi:80`.
3. `locust-worker` : image `locustio/locust`, connectée au master (`--master-host locust-master`), pouvant être mise à l'échelle (`--scale locust-worker=2`).

Commande de lancement :
```bash
docker compose up --build --scale locust-worker=2
```

> `[À insérer : Capture d'écran du terminal montrant le démarrage de docker compose et le résultat de docker ps]`

### 3.4 Intégration Continue CI/CD (`.github/workflows/docker-validation.yml`)
Le pipeline GitHub Actions automatise à chaque `push` ou `pull_request` sur `main` :
1. Le build de l'image Docker (`docker build -t tp4-test .`).
2. L'exécution des tests unitaires (`pytest -v`).
3. Le démarrage du conteneur applicatif et la vérification HTTP (`curl --fail http://localhost:8000/`).
4. L'exécution d'un **smoke test Locust en mode headless** (`10` utilisateurs, `5` utilisateurs/s pendant `10s`) avec arrêt du pipeline en cas d'erreur (`--exit-code-on-error 1`).
5. La sauvegarde du rapport HTML (`locust-smoke-report.html`) en tant qu'artefact GitHub Actions.

---

## 4. Tests, vérification et analyse des résultats

### 4.1 Vérification fonctionnelle (`pytest`)
Avant les tests de charge, les 9 tests unitaires de `test_main.py` ont été exécutés avec `python -m pytest -v` :
- **Résultat observé :** `9 passed` (couvrant `/`, `/addition`, `/multiply`, `/divide`, `/greeting`, `/remove/{id}` existant et inexistant, `/update/{id}`, `/secure` autorisé et non autorisé).

> `[À insérer : Capture d'écran de l'exécution de python -m pytest -v]`

### 4.2 Campagne de tests de charge (Locust Web UI)
Trois scénarios progressifs ont été exécutés via l'interface Web Locust (`http://localhost:8089`) avec 2 workers :

| Scénario | Utilisateurs (`-u`) | Montée (`-r`) | Durée | RPS moyen | Latence p95 (ms) | Taux d'erreur |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Smoke Test** | 10 | 2 /s | 30s | 7,9 | 6 | 0 % (0 / 230) |
| **2. Load Test** | 100 | 10 /s | 1m | 78,3 | 5 | 0 % (0 / 4 390) |
| **3. Stress Test** | 500 | 50 /s | 1m | 399,4 | 4 | 0 % (0 / 22 442) |

> `[À insérer : Capture d'écran de l'onglet Workers montrant les 2 workers connectés]`  
> `[À insérer : Capture d'écran de l'onglet Statistics pour le Load Test (100 utilisateurs)]`  
> `[À insérer : Capture d'écran de l'onglet Charts (Total Requests per Second, Response Times, Number of Users)]`  
> `[À insérer : Capture d'écran du Stress Test (500 utilisateurs) et analyse de la latence / saturation]`

**Interprétation (Smoke Test – 10 utilisateurs, 2/s, 30s) :** Avec 230 requêtes et 0 % d'erreur (7,9 RPS), les temps de réponse sont très faibles (médiane 4 ms, p95 à 6 ms, p99 à 14 ms, max 41 ms sur `/greeting`). Ce test valide l'ensemble des routes FastAPI (y compris le rejet `401` sur `/secure [unauthorized]`) et la connectivité Master/Workers/FastAPI.

**Interprétation (Load Test – 100 utilisateurs, 10/s, 1m) :** À 100 utilisateurs, l'API traite 4 390 requêtes à 78,3 RPS avec 0 % d'erreur (médiane 3 ms, p95 à 5 ms, p99 à 11 ms, moyenne 3,04 ms). La courbe de débit reste parfaitement stable après le *ramp-up* et le léger pic initial de p95 (~35 ms) est absorbé immédiatement.

**Interprétation (Stress Test – 500 utilisateurs, 50/s, 1m) :** L'application atteint 399,4 RPS (22 442 requêtes) sans aucune erreur (0 %). La médiane (2 ms) et le p95 (4 ms) restent très bas, mais on observe un pic initial de p95 à ~75 ms au démarrage et une hausse du p99 à 46 ms (max 99 ms), traduisant les premiers effets de contention sur le conteneur unique FastAPI lors des rafales de connexions.

### 4.3 Vérification du pipeline GitHub Actions
> `[À insérer : Capture d'écran de l'onglet Actions sur GitHub montrant le workflow "Docker Validation" réussi et l'artefact locust-smoke-report]`

### 4.4 Synthèse et observations
- **Scalabilité et débit :** En passant de 10 à 100 puis à 500 utilisateurs simultanés (avec 2 workers), le débit évolue de façon quasi linéaire de **7,9 RPS** (230 requêtes) à **78,3 RPS** (4 390 requêtes), puis **399,4 RPS** (22 442 requêtes), avec **0 % d'erreur** sur l'ensemble des requêtes.
- **Latence et pics de montée en charge :** La latence médiane (2 à 4 ms) et le p95 (4 à 6 ms) restent très faibles. Les graphiques (*Charts*) montrent toutefois un bref pic de latence p95 au début de chaque *ramp-up* (jusqu'à ~75 ms au lancement du Stress Test à 500 utilisateurs), suivi d'une stabilisation immédiate. Sous stress, le p99 passe à **46 ms** (max 99 ms), montrant les premiers signes de contention sur le conteneur unique FastAPI.
- **Fiabilité des endpoints :** L'ensemble des routes (`/`, `/addition`, `/multiply`, `/divide`, `/greeting`, `/update/{id}`, `/remove/{id}`, `/secure`) répond de manière homogène, y compris la validation `401 Unauthorized` sur `/secure [unauthorized]`.

---

## 5. Documentation et reproductibilité

Toutes les commandes permettant d'installer, lancer et reproduire les tests en local, avec Docker Compose ou en mode *headless* (export HTML et CSV) sont documentées dans le fichier `README.md` du dépôt.

### Commandes principales de reproduction
```bash
# 1. Lancer les tests unitaires
python -m pytest -v

# 2. Lancer la stack distribuée (FastAPI + Locust Master + 2 Workers)
docker compose up --build --scale locust-worker=2

# 3. Exécuter un test headless avec export HTML/CSV
locust -f locustfile.py --headless -u 100 -r 10 -t 1m --host http://localhost:8000 --html reports/load.html --csv reports/load
```

---

## Conclusion
Ce projet a permis d'intégrer **Locust** comme brique de validation de performance dans un environnement **DevOps** complet : écriture de scénarios réalistes en Python, exécution distribuée via **Docker Compose**, automatisation dans **GitHub Actions**, et analyse des métriques de latence et de débit sur l'application **FastAPI**.
