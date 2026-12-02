#!/usr/bin/env python3
"""Juge une vidéo déjà tournée : taille, durée, coupures, stabilité.

    python scripts/15_check_video.py video.mp4

Le verdict est « utilisable », « douteux » ou « inutilisable ».
Les seuils sont fixés ici, avant de regarder une vidéo réelle.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import cv2
import numpy as np

LARGEUR_MIN = 640
HAUTEUR_MIN = 360
DUREE_MIN_S = 3.0
CORR_COUPURE = 0.35
DEPLACEMENT_MOBILE = 8.0
DEPLACEMENT_DOUTEUX = 2.0


def _gris(image: np.ndarray) -> np.ndarray:
    if image.ndim == 2:
        return image
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)


def _coupure(gauche: np.ndarray, droite: np.ndarray) -> bool:
    hist_a = cv2.calcHist([_gris(gauche)], [0], None, [32], [0, 256])
    hist_b = cv2.calcHist([_gris(droite)], [0], None, [32], [0, 256])
    cv2.normalize(hist_a, hist_a)
    cv2.normalize(hist_b, hist_b)
    return float(cv2.compareHist(hist_a, hist_b, cv2.HISTCMP_CORREL)) < CORR_COUPURE


def _deplacement(gauche: np.ndarray, droite: np.ndarray) -> float:
    largeur = gauche.shape[1]
    a = cv2.resize(_gris(gauche), (160, 90)).astype(np.float32)
    b = cv2.resize(_gris(droite), (160, 90)).astype(np.float32)
    (dx, dy), _response = cv2.phaseCorrelate(a, b)
    return math.hypot(dx, dy) * (largeur / 160.0)


def _nettete(image: np.ndarray) -> float:
    return float(cv2.Laplacian(_gris(image), cv2.CV_64F).var())


def juger(largeur: int, hauteur: int, duree_s: float, coupures: int, deplacement_median: float) -> tuple[str, str]:
    if duree_s < DUREE_MIN_S:
        return "inutilisable", "trop courte"
    if largeur < LARGEUR_MIN or hauteur < HAUTEUR_MIN:
        return "inutilisable", "trop petite"
    if coupures >= 2:
        return "inutilisable", "coupures"
    if coupures == 1:
        return "douteux", "coupures"
    if deplacement_median > DEPLACEMENT_MOBILE:
        return "inutilisable", "caméra mobile"
    if deplacement_median > DEPLACEMENT_DOUTEUX:
        return "douteux", "caméra mobile"
    return "utilisable", "caméra fixe, un seul plan, taille et durée suffisantes"


def analyser(video: Path | str) -> dict:
    chemin = Path(video)
    capture = cv2.VideoCapture(str(chemin))
    if not capture.isOpened():
        raise FileNotFoundError(f"vidéo illisible : {chemin}")
    largeur = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
    hauteur = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = float(capture.get(cv2.CAP_PROP_FPS) or 0.0)
    frames = []
    while True:
        ok, image = capture.read()
        if not ok:
            break
        frames.append(image)
    capture.release()
    if not frames:
        raise RuntimeError(f"vidéo vide : {chemin}")
    if fps <= 1:
        fps = 25.0
    duree = len(frames) / fps
    pas = 1 if len(frames) <= 400 else max(1, len(frames) // 200)
    indexes = list(range(0, len(frames), pas))
    coupures = 0
    shifts = []
    for left, right in zip(indexes, indexes[1:]):
        if _coupure(frames[left], frames[right]):
            coupures += 1
        shifts.append(_deplacement(frames[left], frames[right]))
    median = float(np.median(shifts)) if shifts else 0.0
    stables = []
    for position, index in enumerate(indexes):
        precedent = shifts[position - 1] if position else 0.0
        if precedent <= DEPLACEMENT_DOUTEUX:
            stables.append(index)
    candidats = stables or indexes
    meilleur = max(candidats, key=lambda index: _nettete(frames[index]))
    verdict, raison = juger(largeur, hauteur, duree, coupures, median)
    return {
        "fichier": chemin.name,
        "largeur": largeur,
        "hauteur": hauteur,
        "fps": round(fps, 2),
        "duree_s": round(duree, 2),
        "images": len(frames),
        "coupures": coupures,
        "deplacement_median_px": round(median, 2),
        "image_calibration": meilleur,
        "verdict": verdict,
        "raison": raison,
    }


def ecrire_clip(chemin: Path | str, images: list[np.ndarray], fps: float) -> Path:
    destination = Path(chemin)
    destination.parent.mkdir(parents=True, exist_ok=True)
    hauteur, largeur = images[0].shape[:2]
    writer = cv2.VideoWriter(str(destination), cv2.VideoWriter_fourcc(*"MJPG"), fps, (largeur, hauteur))
    if not writer.isOpened():
        raise RuntimeError(f"écriture impossible : {destination}")
    for image in images:
        writer.write(image)
    writer.release()
    return destination


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, OSError):
        pass
    parser = argparse.ArgumentParser()
    parser.add_argument("video")
    args = parser.parse_args()
    rapport = analyser(args.video)
    print(f"{rapport['largeur']}×{rapport['hauteur']} px, {rapport['fps']} img/s, {rapport['duree_s']} s")
    print(f"Coupures : {rapport['coupures']}. Déplacement médian : {rapport['deplacement_median_px']} px.")
    print(f"Image proposée pour la calibration : {rapport['image_calibration']}.")
    print(f"{rapport['verdict']} — {rapport['raison']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
