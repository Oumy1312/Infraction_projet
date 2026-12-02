#!/usr/bin/env python3
"""Évalue les détecteurs si les best.pt existent. Sinon, un modèle factice.

Le modèle factice n'est pas un résultat réel. Aucun poids n'est téléchargé.

    python scripts/16_eval_detecteurs.py
"""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))

from src.pipeline import exiger_modeles

REPORT = PROJECT / "reports" / "detecteurs.md"
CIBLE_MAP50_VEHICULES = 0.60
SCENES = PROJECT / "data" / "test_scenes" / "images"


def _iou(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    if inter <= 0:
        return 0.0
    aire_a = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
    aire_b = max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])
    return inter / (aire_a + aire_b - inter)


def score_factice(verites: list[dict], predictions: list[dict], seuil: float = 0.5) -> dict:
    """Apparie des boîtes sur des images dessinées. Ce n'est pas une mAP50."""
    restes = list(predictions)
    vrais = 0
    for verite in verites:
        for index, prediction in enumerate(restes):
            if prediction["classe"] != verite["classe"]:
                continue
            if _iou(verite["boite"], prediction["boite"]) >= seuil:
                vrais += 1
                restes.pop(index)
                break
    precision = vrais / len(predictions) if predictions else 0.0
    rappel = vrais / len(verites) if verites else 0.0
    return {
        "source": "modèle factice, images synthétiques",
        "precision": precision,
        "rappel": rappel,
        "n_verites": len(verites),
        "n_predictions": len(predictions),
    }


def exemple_factice() -> dict:
    verites = [{"classe": 0, "boite": (10, 10, 50, 50)}]
    predictions = [{"classe": 0, "boite": (12, 11, 49, 52)}]
    return score_factice(verites, predictions)


def images_scenes() -> int:
    if not SCENES.is_dir():
        return 0
    return sum(1 for path in SCENES.iterdir() if path.suffix.lower() in {".jpg", ".jpeg", ".png"})


def ecrire(destination: Path | None = None) -> Path:
    cible = destination or REPORT
    try:
        exiger_modeles()
        reel = True
        etat = "les quatre fichiers listés dans configs/modeles.yaml sont présents"
    except FileNotFoundError as exc:
        etat = str(exc)
        reel = False
    factice = exemple_factice()
    scenes = images_scenes()
    lignes = [
        "# Détecteurs",
        "",
        f"- Date : {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"- Cible du cahier des charges : mAP50 des véhicules >= {CIBLE_MAP50_VEHICULES:.2f}.",
        "- Mesure réelle : aucune. Les best.pt de détection ne sont pas encore là.",
        "",
        "## Réel",
        "",
        f"- Nos jeux (`data/processed`, partition test) : non évalué. {etat}",
        "- COCO : non évalué. Ce dépôt ne contient pas le téléchargement COCO ; il se fait dans le notebook Kaggle.",
        f"- Scènes de test (`data/test_scenes`) : {scenes} image(s). Non évalué.",
        "",
        "## Modèle factice",
        "",
        f"- Source : {factice['source']}.",
        f"- Une boîte synthétique, IoU 0,5 : précision {factice['precision']:.2f}, rappel {factice['rappel']:.2f}.",
        "- Ce contrôle vérifie l'appariement. Il ne se compare pas à la cible 0,60.",
        "",
    ]
    if reel:
        lignes.extend(evaluer_presents())
    cible.write_text("\n".join(lignes), encoding="utf-8", newline="\n")
    return cible


def evaluer_presents() -> list[str]:
    """Évalue les best.pt locaux. N'est appelée que si les fichiers existent."""
    from ultralytics import YOLO

    chemins = exiger_modeles()
    jeux = {
        "vehicles": ("nos jeux, data/processed/vehicles/test", PROJECT / "data" / "processed" / "vehicles" / "data.yaml", chemins["vehicles"]),
        "feux": ("nos jeux, data/processed/traffic_lights/test", PROJECT / "data" / "processed" / "traffic_lights" / "data.yaml", chemins["feux"]),
        "plaques": ("nos jeux, data/processed/plates_detection/test", PROJECT / "data" / "processed" / "plates_detection" / "data.yaml", chemins["plaques"]),
    }
    lignes = ["## Chiffres Ultralytics", ""]
    for nom, (source, data_yaml, poids) in jeux.items():
        modele = YOLO(str(poids))
        resultat = modele.val(data=str(data_yaml), split="test", imgsz=640, device="cpu", plots=False, verbose=False)
        lignes.append(f"### {nom}")
        lignes.append("")
        lignes.append(f"Source : {source}. mAP50 : {float(resultat.box.map50):.3f}.")
        if nom == "vehicles":
            lignes.append(f"Cible véhicules >= {CIBLE_MAP50_VEHICULES:.2f}.")
        lignes.append("")
        lignes.append("| Classe | mAP50 | Précision | Rappel |")
        lignes.append("| --- | --- | --- | --- |")
        for index, classe in modele.names.items():
            precision, rappel, ap50, _ap = resultat.box.class_result(index)
            lignes.append(f"| {classe} | {ap50:.3f} | {precision:.3f} | {rappel:.3f} |")
        lignes.append("")
    return lignes


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, OSError):
        pass
    print(ecrire().read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
