# Test de format YOLO

- Date : 2026-11-26 12:21
- But : vérifier que les `data.yaml`, les chemins, les labels et les classes se chargent.
- Réglage : 1 époque, 30 images, imgsz 320, batch 2, CPU, `pretrained=False`, architecture `yolo11.yaml` (échelle n, le premier palier du fichier).
- Ce document ne retient aucune perte ni aucune mAP. Ces chiffres ne sont pas une mesure.

## vehicles

- Chargement : oui, en 30.6 s.
- Classes lues : car, bus, truck, motorcycle.
- Poids apparus hors du dossier d'essai : aucun.
- Verdict téléchargement : aucun .pt téléchargé.
- Fichiers produits par cette époque, puis supprimés avec le dossier d'essai : best.pt, last.pt. Ce ne sont pas des poids pré-entraînés.

## traffic_lights

- Chargement : oui, en 25.5 s.
- Classes lues : traffic_light.
- Poids apparus hors du dossier d'essai : aucun.
- Verdict téléchargement : aucun .pt téléchargé.
- Fichiers produits par cette époque, puis supprimés avec le dossier d'essai : best.pt, last.pt. Ce ne sont pas des poids pré-entraînés.

## plates_detection

- Chargement : oui, en 27.9 s.
- Classes lues : plate.
- Poids apparus hors du dossier d'essai : aucun.
- Verdict téléchargement : aucun .pt téléchargé.
- Fichiers produits par cette époque, puis supprimés avec le dossier d'essai : best.pt, last.pt. Ce ne sont pas des poids pré-entraînés.

Un contrôle des labels, fait avant cet essai, n'a trouvé aucune ligne hors format (5 champs, classe dans l'intervalle, coordonnées entre 0 et 1). Aucun `data.yaml` n'a été modifié.
