
"""Agent déterministe : recommandations contextuelles et explicables."""

from datetime import timedelta

from ..models import AgentRecommendation, AnomalyEvent


SENSOR_LABELS = {
    "moisture": "humidité du sol",
    "temperature": "température de l'air",
    "humidity": "humidité ambiante",
}


def create_recommendation(event):
    kind = event.sensor_type
    value = event.observed_value

    plot = event.plot
    farm = plot.farm
    crop = farm.crop_type or "culture non précisée"

    # Rechercher d'autres types de capteurs en anomalie
    # sur la même parcelle au cours de la dernière heure.
    recent_events = AnomalyEvent.objects.filter(
        plot=plot,
        timestamp__gte=event.timestamp - timedelta(hours=1),
    ).exclude(pk=event.pk)

    other_sensors = set(
        recent_events.values_list("sensor_type", flat=True).distinct()
    )

    current_sensor = SENSOR_LABELS.get(kind, kind)
    other_sensors.discard(kind)

    # Règle 1 : anomalies détectées sur plusieurs types de capteurs.
    if other_sensors:
        detected_sensors = [
            SENSOR_LABELS.get(sensor, sensor)
            for sensor in sorted(other_sensors)
        ]

        action = (
            "Effectuer une inspection globale de la parcelle et vérifier "
            "les différents capteurs ainsi que les conditions environnementales."
        )

        detail = (
            f"Plusieurs types de capteurs présentent des anomalies sur cette "
            f"parcelle au cours de la dernière heure. "
            f"Les autres capteurs concernés sont : "
            f"{', '.join(detected_sensors)}. "
            f"L'anomalie actuelle concerne la {current_sensor}."
        )

    # Règle 2 : humidité du sol anormalement basse.
    elif kind == "moisture" and value is not None and value < 35:
        action = (
            "Vérifier le système d'irrigation et contrôler l'humidité du sol."
        )
        detail = (
            f"L'humidité du sol est de {value:.1f} %, sous le seuil indicatif "
            f"de 35 %. Vérifier l'irrigation, rechercher une éventuelle fuite "
            f"et contrôler le capteur."
        )

    # Règle 3 : température élevée.
    elif kind == "temperature" and value is not None and value > 32:
        action = (
            "Contrôler le stress thermique et vérifier les conditions "
            "environnementales de la parcelle."
        )
        detail = (
            f"La température de l'air atteint {value:.1f} °C, au-dessus "
            f"du seuil indicatif de 32 °C. Vérifier les conditions "
            f"de la parcelle."
        )

    # Règle 4 : température basse.
    elif kind == "temperature" and value is not None and value < 10:
        action = (
            "Vérifier le risque de stress lié au froid et protéger "
            "la culture si nécessaire."
        )
        detail = (
            f"La température de l'air est de {value:.1f} °C, sous "
            f"le seuil indicatif de 10 °C."
        )

    # Règle 5 : humidité ambiante basse.
    elif kind == "humidity" and value is not None and value < 30:
        action = (
            "Vérifier les conditions sèches et l'état hydrique de la parcelle."
        )
        detail = (
            f"L'humidité ambiante est de {value:.1f} %, sous "
            f"le seuil indicatif de 30 %."
        )

    # Règle 6 : humidité ambiante élevée.
    elif kind == "humidity" and value is not None and value > 85:
        action = (
            "Inspecter l'aération et surveiller les risques liés "
            "à l'humidité excessive."
        )
        detail = (
            f"L'humidité ambiante est de {value:.1f} %, au-dessus "
            f"du seuil indicatif de 85 %."
        )

    # Règle 7 : anomalie Isolation Forest dans les seuils indicatifs.
    elif kind == "moisture":
        action = (
            "Vérifier le capteur d'humidité du sol, comparer les dernières "
            "mesures et contrôler l'évolution de l'irrigation."
        )
        detail = (
            f"L'humidité du sol est de {value:.1f} %, dans les seuils "
            f"indicatifs, mais son comportement est inhabituel selon "
            f"Isolation Forest. Il est conseillé de vérifier son évolution "
            f"et la cohérence des mesures."
        )

    elif kind == "temperature":
        action = (
            "Comparer la température avec les mesures précédentes et "
            "vérifier le bon fonctionnement du capteur."
        )
        detail = (
            f"La température de l'air est de {value:.1f} °C, dans les seuils "
            f"indicatifs, mais son comportement est inhabituel selon "
            f"Isolation Forest. Comparer cette mesure à l'historique "
            f"de la parcelle."
        )

    elif kind == "humidity":
        action = (
            "Comparer l'humidité ambiante avec les mesures précédentes "
            "et vérifier le capteur."
        )
        detail = (
            f"L'humidité ambiante est de {value:.1f} %, dans les seuils "
            f"indicatifs, mais son comportement est inhabituel selon "
            f"Isolation Forest. Vérifier l'évolution des mesures."
        )

    # Règle de secours.
    else:
        action = (
            "Surveiller la parcelle et vérifier manuellement le capteur."
        )
        detail = event.description or (
            "Un comportement inhabituel a été détecté."
        )

    explanation = (
        f"Le {event.timestamp:%d/%m/%Y à %H:%M}, la parcelle "
        f"« {plot.name} », consacrée à la culture de {crop}, présente "
        f"une anomalie de type {event.anomaly_type}. "
        f"{detail} "
        f"Indice de confiance indicatif du détecteur : "
        f"{event.model_confidence:.0%}. "
        f"Action proposée : {action}"
    )

    return AgentRecommendation.objects.create(
        anomaly_event=event,
        recommended_action=action,
        explanation_text=explanation,
        confidence=event.model_confidence,
    )
