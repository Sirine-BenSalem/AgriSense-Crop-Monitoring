# Protocole d'évaluation

Le simulateur connaît les scénarios injectés; ces étiquettes constituent le *ground truth* du jeu de test. Il faut conserver, dans un export de test, `is_injected_anomaly` pour chaque mesure afin de calculer les métriques sans utiliser les prédictions comme vérité terrain.

- Precision = TP / (TP + FP)
- Recall = TP / (TP + FN)
- F1 = 2 × Precision × Recall / (Precision + Recall)
- False Positive Rate = FP / (FP + TN)

L'évaluation de l'agent comporte:
1. Pertinence: vérifier qu'une baisse d'humidité déclenche un conseil d'irrigation, une température excessive un conseil de stress thermique, etc.
2. Latence: mesurer le temps entre la détection et la création de la recommandation; cible du cahier des charges: moins d'une seconde.
3. Clarté: vérifier que le texte mentionne date, parcelle, type d'anomalie, valeur, action et confiance.

Évaluation système:
- Latence de bout en bout entre injection et affichage.
- Taux d'erreur des requêtes et stabilité pendant l'ingestion continue.
- Cohérence: chaque mesure sauvegardée doit être relisible via l'API.
