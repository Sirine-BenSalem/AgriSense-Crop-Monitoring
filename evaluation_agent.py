
"""
Evaluation de l'agent intelligent AgriSense.

Mesure :
- Pertinence des recommandations
- Présence et clarté des explications
- Temps de décision
- Respect de l'objectif de latence inférieur à 1 seconde

Les données de test sont annulées à la fin.
"""

import csv
from time import perf_counter

from django.db import transaction
from django.utils import timezone

from agriculture.models import FarmProfile, FieldPlot, AnomalyEvent
from agriculture.services.agent import create_recommendation


SCENARIOS = [
    {
        "sensor": "moisture",
        "value": 27,
        "expected": "irrigation",
        "label": "Humidite du sol basse",
    },
    {
        "sensor": "temperature",
        "value": 36,
        "expected": "stress thermique",
        "label": "Temperature elevee",
    },
    {
        "sensor": "temperature",
        "value": 5,
        "expected": "froid",
        "label": "Temperature basse",
    },
    {
        "sensor": "humidity",
        "value": 92,
        "expected": "aération",
        "label": "Humidite ambiante elevee",
    },
    {
        "sensor": "humidity",
        "value": 20,
        "expected": "sèches",
        "label": "Humidite ambiante basse",
    },
    {
        "sensor": "temperature",
        "value": 23.1,
        "expected": "mesures précédentes",
        "label": "Anomalie Isolation Forest",
    },
]


def evaluate_agent():
    results = []

    farm = FarmProfile.objects.first()

    if farm is None:
        print("ERREUR : aucune ferme disponible pour l'evaluation.")
        return

    print("\n========== EVALUATION AGENT AGRISENSE ==========")

    try:
        with transaction.atomic():

            for index, scenario in enumerate(SCENARIOS):
                plot = FieldPlot.objects.create(
                    farm=farm,
                    name=f"TEST_EVALUATION_{index}",
                    area_hectares=1,
                )

                event = AnomalyEvent.objects.create(
                    plot=plot,
                    anomaly_type=f"{scenario['sensor']}_anomaly",
                    severity="medium",
                    model_confidence=0.80,
                    sensor_type=scenario["sensor"],
                    observed_value=scenario["value"],
                    description="Comportement inhabituel de test",
                    timestamp=timezone.now(),
                )

                start = perf_counter()
                recommendation = create_recommendation(event)
                elapsed_ms = (perf_counter() - start) * 1000

                action = recommendation.recommended_action
                explanation = recommendation.explanation_text

                relevant = scenario["expected"].lower() in action.lower()

                clear = (
                    bool(explanation)
                    and event.plot.name in explanation
                    and scenario["sensor"] in explanation
                    and action in explanation
                )

                latency_ok = elapsed_ms < 1000

                result = {
                    "scenario": scenario["label"],
                    "action": action,
                    "pertinence": "Oui" if relevant else "Non",
                    "explication_claire": "Oui" if clear else "Non",
                    "temps_ms": round(elapsed_ms, 3),
                    "latence_ok": "Oui" if latency_ok else "Non",
                }

                results.append(result)

                print(f"\n{scenario['label']}")
                print("Action :", action)
                print("Pertinence :", result["pertinence"])
                print("Explication claire :", result["explication_claire"])
                print(f"Temps : {elapsed_ms:.3f} ms")
                print("Latence respectee :", result["latence_ok"])

            # Test de recommandation combinee
            plot = FieldPlot.objects.create(
                farm=farm,
                name="TEST_EVALUATION_COMBINE",
                area_hectares=1,
            )

            first_event = AnomalyEvent.objects.create(
                plot=plot,
                anomaly_type="humidity_anomaly",
                severity="medium",
                model_confidence=0.80,
                sensor_type="humidity",
                observed_value=71,
                description="Anomalie de test",
                timestamp=timezone.now(),
            )

            create_recommendation(first_event)

            second_event = AnomalyEvent.objects.create(
                plot=plot,
                anomaly_type="temperature_anomaly",
                severity="medium",
                model_confidence=0.80,
                sensor_type="temperature",
                observed_value=23,
                description="Anomalie de test",
                timestamp=timezone.now(),
            )

            start = perf_counter()
            combined = create_recommendation(second_event)
            elapsed_ms = (perf_counter() - start) * 1000

            relevant = "inspection globale" in combined.recommended_action.lower()

            clear = (
                bool(combined.explanation_text)
                and "humidité ambiante" in combined.explanation_text
                and combined.recommended_action in combined.explanation_text
            )

            results.append({
                "scenario": "Anomalies combinees",
                "action": combined.recommended_action,
                "pertinence": "Oui" if relevant else "Non",
                "explication_claire": "Oui" if clear else "Non",
                "temps_ms": round(elapsed_ms, 3),
                "latence_ok": "Oui" if elapsed_ms < 1000 else "Non",
            })

            print("\nAnomalies combinees")
            print("Action :", combined.recommended_action)
            print("Pertinence :", "Oui" if relevant else "Non")
            print("Explication claire :", "Oui" if clear else "Non")
            print(f"Temps : {elapsed_ms:.3f} ms")

            raise RuntimeError("ANNULATION_EVALUATION")

    except RuntimeError as error:
        if str(error) != "ANNULATION_EVALUATION":
            raise

    # Calcul des indicateurs
    total = len(results)
    relevant_count = sum(r["pertinence"] == "Oui" for r in results)
    clear_count = sum(r["explication_claire"] == "Oui" for r in results)
    latency_count = sum(r["latence_ok"] == "Oui" for r in results)
    average_time = sum(r["temps_ms"] for r in results) / total

    print("\n========== BILAN GLOBAL ==========")
    print(f"Scenarios testes : {total}")
    print(f"Pertinence : {relevant_count}/{total} ({relevant_count / total * 100:.1f}%)")
    print(f"Explications claires : {clear_count}/{total} ({clear_count / total * 100:.1f}%)")
    print(f"Latence respectee : {latency_count}/{total} ({latency_count / total * 100:.1f}%)")
    print(f"Temps moyen : {average_time:.3f} ms")

    with open("evaluation_agent_results.csv", "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=results[0].keys(), delimiter=";")
        writer.writeheader()
        writer.writerows(results)

    print("\nFichier genere : evaluation_agent_results.csv")
    print("Les donnees temporaires ont ete annulees.")


if __name__ == "__main__":
    evaluate_agent()
