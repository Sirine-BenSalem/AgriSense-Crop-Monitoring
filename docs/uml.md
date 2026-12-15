# Modélisation UML

## Diagramme de classes (Mermaid)
```mermaid
classDiagram
  class User
  class FarmProfile {
    owner
    name
    location
    size_hectares
    crop_type
  }
  class FieldPlot {
    farm
    name
    crop_variety
    area_hectares
  }
  class SensorReading {
    timestamp
    sensor_type
    value
    source
  }
  class AnomalyEvent {
    timestamp
    anomaly_type
    severity
    model_confidence
    is_resolved
  }
  class AgentRecommendation {
    timestamp
    recommended_action
    explanation_text
    confidence
  }
  User "1" --> "*" FarmProfile
  FarmProfile "1" --> "*" FieldPlot
  FieldPlot "1" --> "*" SensorReading
  FieldPlot "1" --> "*" AnomalyEvent
  AnomalyEvent "1" --> "0..1" AgentRecommendation
```

## Règles de gestion
- Une ferme appartient à un utilisateur.
- Une ferme possède plusieurs parcelles.
- Une parcelle reçoit plusieurs mesures de capteurs.
- Une anomalie est rattachée à une parcelle.
- Une anomalie peut produire une recommandation unique.
