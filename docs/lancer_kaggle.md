# Lancer l'entraînement sur Kaggle

La machine locale n'entraîne pas les détecteurs YOLO, sauf le test de format d'une époque décrit dans `reports/test_format_yolo.md`. L'entraînement se fait sur Kaggle, à partir de zéro.

## Envoyer les images

```bash
python scripts/05_package_kaggle.py
```

Le zip est `data/kaggle/infraction_processed.zip`. Il contient `vehicles`, `traffic_lights`, `plates_detection` et `test_scenes`. Il ne contient pas de poids.

Sur Kaggle : New Dataset, envoyer ce zip. Le notebook le trouve sous `/kaggle/input/`.

## Notebooks

1. `notebooks/kaggle_01_coco.ipynb` télécharge COCO (véhicules, feux positifs, négatifs). Rien n'est entraîné.
2. `notebooks/kaggle_02_train.ipynb` entraîne une tâche. `TASK` vaut `vehicles`, `traffic_lights` ou `plates_detection`.
3. `notebooks/kaggle_03_ocr.ipynb` et `notebooks/kaggle_04_crnn.ipynb` concernent les plaques, pas les détecteurs YOLO.

## Réglages à ne pas changer

- `pretrained=False` et l'architecture `yolo11.yaml`. Ne pas charger `yolo11n.pt`, `yolov8n.pt` ni `yolov4-obj.weights`.
- `SMOKE = True` fait un passage court. Le passer à `False` pour les 250 époques.
- `RESUME = True` ne reprend que le `last.pt` déjà produit par une session précédente.
- Le notebook s'arrête si un autre `.pt` est présent ou si le journal signale un téléchargement de poids.

À la fin, copier `vehicles_best.pt`, `feux_best.pt` et `plaques_best.pt` dans `data/models/`. Les chemins sont dans `configs/modeles.yaml`. `config.yaml` ne se modifie pas pour ça.
