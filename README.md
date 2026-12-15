# AgriSense — AI-Enhanced Crop Monitoring Platform

Projet DS2 — ISG Tunis — Django 5, DRF, PostgreSQL, ML et agent explicable.

## 1. Prérequis
- Python 3.11 ou 3.12
- Docker Desktop + Docker Compose (méthode recommandée)
- Git (facultatif)

## 2. Démarrage avec Docker
```bash
cp .env.example .env
docker compose up --build
```
Ouvrir:
- Application: http://127.0.0.1:8000/
- Administration: http://127.0.0.1:8000/admin/
- Documentation API Swagger: http://127.0.0.1:8000/api/docs/

Créer le compte admin:
```bash
docker compose exec web python manage.py createsuperuser
```
Créer les données de démonstration:
```bash
docker compose exec web python manage.py seed_demo
```
Compte démo: `farmer` / `Farmer123!` (à changer après démonstration).

## 3. Démarrage local sans Docker
```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# Linux/macOS:
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```
Sans `POSTGRES_HOST` dans `.env`, le projet utilise SQLite pour le développement local. Puis:
```bash
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

## 4. Obtenir un JWT
```bash
curl -X POST http://127.0.0.1:8000/api/token/ -H "Content-Type: application/json" -d '{"username":"farmer","password":"Farmer123!"}'
```
Copier `access` dans les appels API:
```bash
curl http://127.0.0.1:8000/api/plots/ -H "Authorization: Bearer VOTRE_ACCESS_TOKEN"
```

## 5. Lancer le simulateur
Installer `requests` si nécessaire (`pip install requests`), puis:
```bash
python simulator/sensor_simulator.py --token VOTRE_ACCESS_TOKEN --plot 1 --count 50 --interval 1
```
Scénarios:
```bash
python simulator/sensor_simulator.py --token TOKEN --plot 1 --count 30 --scenario drop
python simulator/sensor_simulator.py --token TOKEN --plot 1 --count 30 --scenario spike
python simulator/sensor_simulator.py --token TOKEN --plot 1 --count 30 --scenario drift
```
Le simulateur envoie trois mesures par cycle: humidité du sol, température et humidité ambiante.

## 6. API principale
| Méthode | Endpoint | Description |
|---|---|---|
| POST | `/api/token/` | Obtenir les tokens JWT |
| POST | `/api/token/refresh/` | Renouveler le token |
| GET/POST | `/api/farms/` | Lire/créer une ferme |
| GET/POST | `/api/plots/` | Lire/créer une parcelle |
| GET/POST | `/api/sensor-readings/` | Ingérer/lire les mesures; filtre `?plot=id` |
| GET | `/api/anomalies/` | Lister les anomalies |
| GET | `/api/recommendations/` | Lister les recommandations |
| GET | `/api/health/` | Vérifier l'API |
| GET | `/api/docs/` | Documentation interactive |

## 7. Modèle et agent
La détection combine:
- Seuils indicatifs: humidité du sol <35% ou >85%; température <10°C ou >32°C; humidité ambiante <30% ou >85%.
- Isolation Forest: apprentissage non supervisé sur l'historique récent (à partir de 20 observations) pour repérer les valeurs atypiques.

L'agent applique des règles déterministes. Il ne fait pas appel à un LLM. Chaque événement produit une recommandation et un texte explicatif. Les seuils du sujet sont indicatifs et doivent être adaptés à la culture, au stade de croissance et au contexte local.

## 8. Tests
```bash
python manage.py test
```
Les tests couvrent l'ingestion, le rejet des valeurs hors limites et la génération d'une anomalie/recommandation.

## 9. Rôles et sécurité
- Authentification API JWT.
- Utilisateur standard: données de ses fermes uniquement.
- Staff/superuser: accès global.
- Validation DRF: type de capteur et plage de valeurs.
- ORM Django pour les requêtes paramétrées.
- Secrets et configuration dans `.env`; ne jamais committer ce fichier.
- En production: définir une vraie `SECRET_KEY`, `DEBUG=0`, HTTPS, ALLOWED_HOSTS, politique CORS/CSRF, sauvegardes et rotation des secrets.

## 10. Limites connues et améliorations
- Les séries sont synthétiques; elles ne remplacent pas une calibration terrain.
- Le score Isolation Forest est une mesure relative et non une probabilité médicale/agronomique.
- La détection actuelle est synchrone pour garder le prototype simple. Pour un fort débit, envisager Celery/Redis et traitement par lots.
- Les valeurs de seuil sont indicatives; adapter par culture et région.
- Le simulateur produit des anomalies de scénario, mais un export avec labels `ground truth` devra être conservé pour une évaluation quantitative rigoureuse.
- La plateforme ne commande pas directement l'irrigation: elle fournit des alertes d'aide à la décision.

## 11. Livrables du sujet
- Code source: présent dans ce dossier.
- UML: `docs/uml.md`.
- Architecture et flux: `docs/architecture.md`.
- Méthode d'évaluation: `docs/evaluation.md`.
- Captures d'écran: à réaliser après lancement sur votre machine (elles doivent refléter l'exécution réelle).
- Vidéo de démonstration: enregistrer une démonstration locale après lancement.
- Déploiement: `Dockerfile`, `docker-compose.yml`, `entrypoint.sh`.

## 12. Structure
```text
crop_monitoring_platform/
├── agriculture/          # modèles, API, services ML et agent
├── config/               # configuration Django
├── docs/                 # UML, architecture, évaluation
├── simulator/             # générateur de capteurs
├── templates/             # interface web
├── tests/                 # tests automatisés
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```
