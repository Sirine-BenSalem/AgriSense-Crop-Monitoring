
"""
AgriSense - Evaluation indépendante du système de détection
Comparaison :
1. Seuils métier
2. Isolation Forest
3. Détection hybride

Les données sont synthétiques et indépendantes de la base Django.
Aucune donnée existante n'est supprimée ou modifiée.
"""

import numpy as np
import pandas as pd

from sklearn.ensemble import IsolationForest
from sklearn.metrics import (
    confusion_matrix,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

# Reproductibilité
RANDOM_STATE = 42
rng = np.random.default_rng(RANDOM_STATE)

# Seuils identiques à ceux du projet
LIMITS = {
    "moisture": (35, 85),
    "temperature": (10, 32),
    "humidity": (30, 85),
}

# Distribution des mesures normales
NORMAL_RANGES = {
    "moisture": (48, 72),
    "temperature": (18, 29),
    "humidity": (45, 75),
}


def generate_data(sensor, n_train=600, n_test=300):
    """Génère des données normales et des anomalies connues."""

    low, high = NORMAL_RANGES[sensor]

    # Apprentissage : uniquement des données normales
    train = rng.uniform(low, high, n_train)

    # Test : 75 % de données normales, 25 % d'anomalies
    n_anomalies = n_test // 4
    n_normal = n_test - n_anomalies

    normal = rng.uniform(low, high, n_normal)

    # Deux catégories d'anomalies :
    # anomalies dépassant les seuils et anomalies contextuelles
    n_extreme = n_anomalies // 2
    n_contextual = n_anomalies - n_extreme

    if sensor == "moisture":
        extreme = rng.uniform(15, 34, n_extreme)
        contextual = rng.uniform(36, 43, n_contextual)

    elif sensor == "temperature":
        extreme = rng.uniform(33, 45, n_extreme)
        contextual = rng.uniform(30, 31.8, n_contextual)

    else:
        extreme = rng.uniform(86, 98, n_extreme)
        contextual = rng.uniform(80, 84, n_contextual)

    anomalies = np.concatenate([extreme, contextual])

    X_test = np.concatenate([normal, anomalies])
    y_test = np.concatenate([
        np.zeros(n_normal, dtype=int),
        np.ones(n_anomalies, dtype=int)
    ])

    # Mélange aléatoire des observations de test
    indices = rng.permutation(n_test)

    return train.reshape(-1, 1), X_test[indices].reshape(-1, 1), y_test[indices]


def threshold_detection(sensor, X):
    """Détection par les seuils métier."""

    low, high = LIMITS[sensor]
    values = X.ravel()

    return ((values < low) | (values > high)).astype(int)


def isolation_forest_detection(train, X):
    """Détection par Isolation Forest."""

    model = IsolationForest(
        n_estimators=100,
        contamination=0.05,
        random_state=RANDOM_STATE
    )

    model.fit(train)

    predictions = model.predict(X)

    return (predictions == -1).astype(int)


def calculate_metrics(y_true, y_pred):
    """Calcule les métriques de classification."""

    tn, fp, fn, tp = confusion_matrix(
        y_true, y_pred, labels=[0, 1]
    ).ravel()

    fpr = fp / (fp + tn) if (fp + tn) else 0

    return {
        "Accuracy": accuracy_score(y_true, y_pred),
        "Precision": precision_score(
            y_true, y_pred, zero_division=0
        ),
        "Recall": recall_score(
            y_true, y_pred, zero_division=0
        ),
        "F1-score": f1_score(
            y_true, y_pred, zero_division=0
        ),
        "FPR": fpr,
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "TP": tp,
    }


def main():

    results = []

    for sensor in LIMITS:

        train, X_test, y_test = generate_data(sensor)

        # Méthode 1 : seuils métier
        pred_threshold = threshold_detection(sensor, X_test)

        # Méthode 2 : Isolation Forest
        pred_if = isolation_forest_detection(train, X_test)

        # Méthode 3 : méthode hybride
        pred_hybrid = (
            (pred_threshold == 1) | (pred_if == 1)
        ).astype(int)

        methods = {
            "Seuils métier": pred_threshold,
            "Isolation Forest": pred_if,
            "Détection hybride": pred_hybrid,
        }

        for method_name, predictions in methods.items():

            metrics = calculate_metrics(y_test, predictions)

            results.append({
                "Capteur": sensor,
                "Méthode": method_name,
                **metrics
            })

    df = pd.DataFrame(results)

    # Affichage
    print("\n========== EVALUATION AGRISENSE ==========\n")

    print(df.to_string(
        index=False,
        formatters={
            "Accuracy": "{:.3f}".format,
            "Precision": "{:.3f}".format,
            "Recall": "{:.3f}".format,
            "F1-score": "{:.3f}".format,
            "FPR": "{:.3f}".format,
        }
    ))

    # Sauvegarde des résultats
    df.to_csv(
        "evaluation_results.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("\nRésultats sauvegardés dans evaluation_results.csv")


if __name__ == "__main__":
    main()
