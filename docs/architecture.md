# Architecture technique

## Composants
- **Simulator** : génère des séries temporelles synthétiques et envoie les mesures en HTTP POST.
- **Django + DRF** : authentifie les utilisateurs, valide les entrées et expose les ressources REST.
- **PostgreSQL** : stocke fermes, parcelles, mesures, événements et recommandations.
- **ML** : règles de seuil de base et Isolation Forest sur l'historique récent d'une parcelle.
- **Agent** : moteur déterministe de règles et génération d'explications lisibles.
- **Interface** : pages Django Templates, Bootstrap et Chart.js.

## Flux
1. Le simulateur génère une mesure.
2. `POST /api/sensor-readings/` valide et enregistre la mesure.
3. Le serializer déclenche le service de détection.
4. Si anomalie, `AnomalyEvent` est créé.
5. L'agent génère `AgentRecommendation`.
6. Le dashboard consulte les mesures, anomalies et recommandations.

## Diagramme de séquence (Mermaid)
```mermaid
sequenceDiagram
  participant S as Simulateur
  participant API as Django REST API
  participant DB as PostgreSQL
  participant ML as Détection ML
  participant A as Agent
  participant UI as Dashboard
  S->>API: POST mesure capteur
  API->>API: Validation DRF
  API->>DB: Enregistrer SensorReading
  API->>ML: analyze_reading()
  ML->>DB: Créer AnomalyEvent si anomalie
  DB->>A: événement disponible
  A->>DB: Créer AgentRecommendation
  UI->>API: GET anomalies / readings
  API-->>UI: JSON
```
