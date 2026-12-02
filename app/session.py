"""Réglages de session. N'écrit jamais le config.yaml du projet."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import yaml

from src.acquisition import Frame

PROJECT = Path(__file__).resolve().parents[1]
PROJECT_CONFIG = (PROJECT / "config.yaml").resolve()


def assert_session_path(path: Path) -> Path:
    destination = Path(path).resolve()
    if destination == PROJECT_CONFIG:
        raise ValueError("le config.yaml du projet ne doit pas être modifié")
    return destination


def session_config(base: dict, stop_line: list[float], feu_zone: list[float], backend: str = "hsv") -> dict:
    payload = yaml.safe_load(yaml.safe_dump(base))
    payload.setdefault("feu", {})
    payload["feu"]["backend"] = backend
    payload.setdefault("scene", {})
    payload["scene"]["stop_line"] = [float(value) for value in stop_line]
    payload["scene"]["feu_zone"] = [float(value) for value in feu_zone]
    return payload


def mesures_calibration(width: int, height: int, stop_line: list[float], feu_zone: list[float]) -> dict:
    """Taille en pixels du feu et de la ligne d'arrêt. Avertit sous 20 px de haut."""
    x1, y1, x2, y2 = feu_zone
    largeur = abs(float(x2) - float(x1)) * width
    hauteur = abs(float(y2) - float(y1)) * height
    ax, ay, bx, by = (float(value) for value in stop_line)
    longueur = ((bx - ax) * width) ** 2 + ((by - ay) * height) ** 2
    return {
        "largeur_feu_px": int(round(largeur)),
        "hauteur_feu_px": int(round(hauteur)),
        "longueur_ligne_px": int(round(longueur ** 0.5)),
        "avertissement_feu": hauteur < 20,
    }


def texte_calibration(mesures: dict) -> list[str]:
    lignes = [
        f"Feu : {mesures['largeur_feu_px']} × {mesures['hauteur_feu_px']} px.",
        f"Ligne d'arrêt : {mesures['longueur_ligne_px']} px.",
    ]
    if mesures["avertissement_feu"]:
        lignes.append("Le feu fait moins de 20 px de haut.")
    return lignes


def write_session(path: Path, payload: dict) -> Path:
    destination = assert_session_path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(yaml.safe_dump(payload, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return destination


def demo_frames(count: int = 40, fps: float = 10.0) -> list[Frame]:
    """Scène peinte : feu rouge, puis gris, puis vert. Le véhicule descend."""
    frames = []
    for index in range(count):
        image = np.zeros((240, 320, 3), dtype=np.uint8)
        image[:, :] = (30, 30, 30)
        if index < 25:
            color = (0, 0, 220)
        elif index < 30:
            color = (90, 90, 90)
        else:
            color = (0, 180, 0)
        image[12:60, 144:176] = color
        frames.append(Frame(index=index, time_s=index / fps, image=image))
    return frames


def demo_detect(_image, index: int) -> list[dict]:
    bottom = 80 + index * 6
    return [{"xyxy": (140, bottom - 40, 190, bottom), "conf": 0.86, "cls": 0, "track_id": 1, "kind": "vehicle"}]
