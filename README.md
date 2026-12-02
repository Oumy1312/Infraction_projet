# Détection d'infraction au feu rouge

Les détecteurs s'entraînent de zéro. Aucun poids pré-entraîné n'est chargé.
Le dossier source `Infraction`, à côté de ce projet, n'est jamais modifié.
`quarantine/` n'est pas relu.

## Installation

Python 3.10 ou plus. Les versions sont fixées dans `requirements.txt` (torch CPU).

```bash
python -m pip install -r requirements.txt
```

## Ordre des scripts

Sans `--apply`, la copie reste une simulation.

```bash
python scripts/00_analyze_mess.py
python scripts/01_reorganize.py
python scripts/02_affiner_a_trier.py
python scripts/03_copier_tri.py
python scripts/03_copier_tri.py --apply
python scripts/03_polygones.py
python scripts/03_validate.py
python scripts/03_classes.py
python scripts/03_decouper.py
python scripts/04_controles_pre_train.py
python scripts/05_vehicules_revise.py
python scripts/05_classes_couleur.py
python scripts/05_package_kaggle.py
```

D'autres scripts portent le même préfixe de phase, puis un numéro libre :

| Script | Rôle |
| --- | --- |
| `scripts/17_coco_vehicles.py` | Export COCO, lancé sur Kaggle, pas en local |
| `scripts/18_reequilibrer_feux.py` | Ancien essai de rééquilibrage des feux. Le découpage validé n'est pas refait |
| `scripts/19_synth_plates.py` | Plaques synthétiques pour l'OCR |
| `scripts/06_eval_hsv.py` | Couleur HSV sur un tiers tenu à l'écart |
| `scripts/10_demo_video.py` | Scène peinte dans le pipeline, sans poids |
| `scripts/15_check_video.py` | Taille, durée, coupures et stabilité d'une vidéo existante |
| `scripts/16_eval_detecteurs.py` | mAP des best.pt, ou un contrôle factice s'ils manquent |
| `scripts/22_test_format_yolo.py` | Une époque, 30 images, pour vérifier le format. Pas une mesure |

## Entraînement

Le mode d'emploi Kaggle est dans `docs/lancer_kaggle.md`.

1. `python scripts/05_package_kaggle.py`
2. Envoyer `data/kaggle/infraction_processed.zip`.
3. `notebooks/kaggle_02_train.ipynb`, une tâche à la fois, `pretrained=False`.

`scripts/22_test_format_yolo.py` est la seule passe YOLO locale : elle vérifie que les `data.yaml` se chargent. Elle ne produit pas une métrique. Les `best.pt` revenus de Kaggle se placent aux chemins de `configs/modeles.yaml`. `config.yaml` ne contient pas ces chemins.

## Pipeline

`src/pipeline.py` enchaîne l'acquisition, la couleur du feu, ByteTrack, le franchissement et la preuve. Sans les `best.pt`, `exiger_modeles()` s'arrête avec la liste des fichiers absents. Le mode démo ne les charge pas.

```bash
python scripts/10_demo_video.py
pytest
```

## Interface

```bash
streamlit run app/main.py
```

La calibration (ligne d'arrêt, zone du feu, taille en pixels) s'enregistre dans `app/sessions/`, jamais dans le `config.yaml` du projet. Un feu de moins de 20 px de haut affiche un avertissement.

## Vidéos

Nous ne filmons pas. `docs/guide_choix_videos.md` dit comment choisir des vidéos libres de droits. Le tableau vide est `data/test_scenes/videos.csv`.
