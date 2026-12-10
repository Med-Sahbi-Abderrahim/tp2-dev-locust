# Projet DevOps – Tests de performance et de charge avec Locust (FastAPI)

Ce projet met en œuvre des tests de performance et de charge avec **Locust** sur l'application **FastAPI**, avec une architecture distribuée **Docker Compose (Master/Worker)**, plusieurs scénarios de charge, et une intégration **CI/CD GitHub Actions**.

## Structure du projet

- `main.py` : Application FastAPI (`/`, `/addition`, `/secure`)
- `test_main.py` : Tests unitaires/fonctionnels `pytest`
- `locustfile.py` : Scénarios utilisateurs Locust
- `Dockerfile` : Image Docker de l'application FastAPI
- `docker-compose.yml` : Stack distribuée (`fastapi`, `locust-master`, `locust-worker`)
- `.github/workflows/docker-validation.yml` : Pipeline CI/CD (build Docker, `pytest`, smoke test Locust)

---

## 1. Lancement avec Docker Compose (Mode distribué recommandé)

Démarrer l'application FastAPI, le master Locust et 2 workers :

```bash
docker compose up --build --scale locust-worker=2
```

- **Application FastAPI :** http://localhost:8000/docs
- **Interface Web Locust :** http://localhost:8089

Pour arrêter la stack :

```bash
docker compose down
```

---

## 2. Lancement en local (sans Docker)

Installer les dépendances :

```bash
pip install -r requirements.txt -r requirements-locust.txt
```

Démarrer FastAPI :

```bash
uvicorn main:app --host 127.0.0.1 --port 8000
```

Dans un second terminal, démarrer Locust (interface Web sur http://localhost:8089) :

```bash
locust -f locustfile.py --host http://127.0.0.1:8000
```

---

## 3. Scénarios de tests (Mode Headless + Export HTML/CSV)

### Scénario 1 : Smoke Test (Validation rapide)
```bash
locust -f locustfile.py --headless -u 10 -r 2 -t 15s --host http://localhost:8000 --html reports/smoke.html
```

### Scénario 2 : Load Test (Charge nominale)
```bash
locust -f locustfile.py --headless -u 100 -r 10 -t 1m --host http://localhost:8000 --html reports/load.html --csv reports/load
```

### Scénario 3 : Stress Test (Montée en charge)
```bash
locust -f locustfile.py --headless -u 500 -r 50 -t 1m --host http://localhost:8000 --html reports/stress.html --csv reports/stress
```

---

## 4. Tests unitaires

```bash
python -m pytest -v
```
