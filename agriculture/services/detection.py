
"""
Détection hybride des anomalies agricoles.

- Seuils métier propres à chaque capteur.
- Isolation Forest entraîné sur l'historique du même capteur.
- La mesure courante est exclue de l'entraînement.
- Confiance heuristique basée sur les éléments de détection.
"""

import numpy as np

from sklearn.ensemble import IsolationForest

from ..models import SensorReading, AnomalyEvent
from .agent import create_recommendation


LIMITS = {
    "moisture": {"low": 35, "high": 85},
    "temperature": {"low": 10, "high": 32},
    "humidity": {"low": 30, "high": 85},
}


def detect_with_isolation_forest(reading):
    """
    Entraîne Isolation Forest sur les mesures historiques
    du même capteur et évalue la mesure courante.

    Le score retourné est un score d'anomalie brut,
    et non une probabilité calibrée.
    """

    qs = (
        SensorReading.objects
        .filter(
            plot=reading.plot,
            sensor_type=reading.sensor_type
        )
        .exclude(pk=reading.pk)
        .order_by("-timestamp")[:120]
    )

    values = np.array(
        [[r.value] for r in qs],
        dtype=float
    )

    # Historique insuffisant pour entraîner le modèle.
    if len(values) < 20:
        return False, 0.0

    model = IsolationForest(
        n_estimators=100,
        contamination=0.05,
        random_state=42
    )

    model.fit(values)

    prediction = int(
        model.predict([[reading.value]])[0]
    )

    score = float(
        -model.decision_function([[reading.value]])[0]
    )

    return prediction == -1, score


def analyze_reading(reading):

    limits = LIMITS.get(reading.sensor_type)

    if limits is None:
        return None

    reasons = []

    threshold_anomaly = False

    # Vérification des seuils métier.
    if reading.value < limits["low"]:
        threshold_anomaly = True
        reasons.append(
            f"Valeur inférieure au seuil indicatif "
            f"({limits['low']})."
        )

    elif reading.value > limits["high"]:
        threshold_anomaly = True
        reasons.append(
            f"Valeur supérieure au seuil indicatif "
            f"({limits['high']})."
        )

    # Détection par apprentissage non supervisé.
    ml_anomaly, ml_score = detect_with_isolation_forest(
        reading
    )

    if ml_anomaly:
        reasons.append(
            "Comportement inhabituel détecté par Isolation Forest."
        )

    # Aucune anomalie détectée.
    if not reasons:
        return None

    # Estimation heuristique de la confiance.
    # Ce n'est pas une probabilité statistique calibrée.
    if threshold_anomaly and ml_anomaly:
        confidence = 0.90

    elif threshold_anomaly:
        confidence = 0.75

    else:
        confidence = 0.55

    # Détermination de la gravité.
    severity = "medium"

    if (
        reading.sensor_type == "moisture"
        and reading.value < 25
    ):
        severity = "high"

    # Création de l'événement.
    event = AnomalyEvent.objects.create(
        plot=reading.plot,
        anomaly_type=f"{reading.sensor_type}_anomaly",
        severity=severity,
        model_confidence=confidence,
        sensor_type=reading.sensor_type,
        observed_value=reading.value,
        description=" ".join(reasons),
    )

    # Déclenchement automatique de l'agent.
    create_recommendation(event)

    return event
