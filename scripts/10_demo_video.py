#!/usr/bin/env python3
"""Joue la scène de démonstration dans le pipeline, sans poids entraîné.

    python scripts/10_demo_video.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import importlib.util

from app.session import demo_detect, demo_frames
from src.pipeline import load_project_config, run


def _video():
    spec = importlib.util.spec_from_file_location("check_video", ROOT / "scripts" / "15_check_video.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def ecrire_demo(destination: Path | str) -> Path:
    images = [frame.image for frame in demo_frames()]
    return _video().ecrire_clip(destination, images, fps=10.0)


def analyser_demo() -> dict:
    """Réutilise les images peintes. La vidéo n'est qu'une copie de la même scène."""
    frames = demo_frames()
    index = {"n": 0}

    def detect(_image: np.ndarray):
        courant = index["n"]
        index["n"] += 1
        return demo_detect(_image, courant)

    return run(frames, detect, load_project_config())


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, OSError):
        pass
    video = ROOT / "data" / "tmp_demo" / "demo.avi"
    ecrire_demo(video)
    resultat = analyser_demo()
    print(f"Vidéo de démonstration : {video}")
    print(f"Infractions sur la scène peinte : {len(resultat['events'])}. Source : synthétique, pas une vidéo réelle.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
