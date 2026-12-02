# Détecteurs

- Date : 2026-11-26 17:34
- Cible du cahier des charges : mAP50 des véhicules >= 0.60.
- Mesure réelle : aucune. Les best.pt de détection ne sont pas encore là.

## Réel

- Nos jeux (`data/processed`, partition test) : non évalué. Modèles entraînés introuvables. Le mode démo ne les charge pas. Fichiers absents : vehicles (C:\Users\user\Desktop\Infraction_projet\data\models\vehicles_best.pt) ; feux (C:\Users\user\Desktop\Infraction_projet\data\models\feux_best.pt) ; plaques (C:\Users\user\Desktop\Infraction_projet\data\models\plaques_best.pt)
- COCO : non évalué. Ce dépôt ne contient pas le téléchargement COCO ; il se fait dans le notebook Kaggle.
- Scènes de test (`data/test_scenes`) : 0 image(s). Non évalué.

## Modèle factice

- Source : modèle factice, images synthétiques.
- Une boîte synthétique, IoU 0,5 : précision 1.00, rappel 1.00.
- Ce contrôle vérifie l'appariement. Il ne se compare pas à la cible 0,60.
