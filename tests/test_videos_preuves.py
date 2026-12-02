import importlib.util
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from app.session import mesures_calibration, texte_calibration
from src.pipeline import exiger_modeles
from src.preuve import VISAGES_REFUSES, preparer_image

ROOT = Path(__file__).resolve().parents[1]


def _video():
    spec = importlib.util.spec_from_file_location("check_video", ROOT / "scripts" / "15_check_video.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _eval():
    spec = importlib.util.spec_from_file_location("eval_detecteurs", ROOT / "scripts" / "16_eval_detecteurs.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _scene(largeur: int, hauteur: int, n: int, deplacer: bool = False, couper: bool = False) -> list[np.ndarray]:
    base = np.full((hauteur, largeur, 3), 40, dtype=np.uint8)
    base[20:160, 20:220] = (180, 180, 180)
    base[180 : hauteur - 20, largeur // 2 : largeur - 20] = (90, 90, 90)
    images = []
    for index in range(n):
        image = np.roll(base, index * 12, axis=1) if deplacer else base.copy()
        if couper and index >= n // 2:
            image = np.full_like(image, 220)
        images.append(image)
    return images


def test_video_fixe_est_utilisable(tmp_path: Path):
    video = _video()
    chemin = video.ecrire_clip(tmp_path / "fixe.avi", _scene(640, 360, 40), 10)
    rapport = video.analyser(chemin)
    assert rapport["verdict"] == "utilisable"
    assert rapport["coupures"] == 0
    assert 0 <= rapport["image_calibration"] < 40


def test_video_trop_petite_ou_trop_courte(tmp_path: Path):
    video = _video()
    petite = video.analyser(video.ecrire_clip(tmp_path / "petite.avi", _scene(320, 240, 40), 10))
    courte = video.analyser(video.ecrire_clip(tmp_path / "courte.avi", _scene(640, 360, 10), 10))
    assert petite["verdict"] == "inutilisable" and petite["raison"] == "trop petite"
    assert courte["verdict"] == "inutilisable" and courte["raison"] == "trop courte"


def test_video_coupee_ou_mobile(tmp_path: Path):
    video = _video()
    coupee = video.analyser(video.ecrire_clip(tmp_path / "coupee.avi", _scene(640, 360, 40, couper=True), 10))
    mobile = video.analyser(video.ecrire_clip(tmp_path / "mobile.avi", _scene(640, 360, 40, deplacer=True), 10))
    assert coupee["verdict"] in {"douteux", "inutilisable"}
    assert coupee["raison"] == "coupures"
    assert mobile["verdict"] == "inutilisable"
    assert mobile["raison"] == "caméra mobile"


def test_avertissement_si_le_feu_est_trop_petit():
    petit = mesures_calibration(320, 240, [0.0, 0.5, 1.0, 0.5], [0.40, 0.10, 0.50, 0.15])
    assert petit["hauteur_feu_px"] == 12
    assert "moins de 20" in texte_calibration(petit)[-1]
    grand = mesures_calibration(320, 240, [0.0, 0.62, 1.0, 0.62], [0.45, 0.05, 0.55, 0.25])
    assert grand["hauteur_feu_px"] == 48
    assert grand["avertissement_feu"] is False


def test_modeles_absents_message_clair():
    with pytest.raises(FileNotFoundError) as exc:
        exiger_modeles()
    message = str(exc.value)
    assert "vehicles_best.pt" in message
    assert "feux_best.pt" in message
    assert "plaques_best.pt" in message


def test_floute_la_plaque_et_refuse_les_visages(tmp_path: Path):
    source = tmp_path / "scene.png"
    scene = Image.new("RGB", (80, 60), (255, 0, 0))
    for x in range(10, 40):
        for y in range(10, 40):
            scene.putpixel((x, y), (255, 255, 255) if (x + y) % 2 == 0 else (0, 0, 0))
    scene.save(source, format="PNG")
    floutee = preparer_image(source, tmp_path / "plaque.png", [(10, 10, 40, 40)], flouter_plaques=True)
    with Image.open(floutee) as image:
        assert image.getpixel((20, 20)) not in {(255, 255, 255), (0, 0, 0)}
        assert image.getpixel((70, 50)) == (255, 0, 0)
    with pytest.raises(RuntimeError, match="pré-entraîné"):
        preparer_image(source, tmp_path / "visage.jpg", [], flouter_visages=True)
    assert "pré-entraîné" in VISAGES_REFUSES


def test_score_factice_n_est_pas_une_map(tmp_path: Path):
    module = _eval()
    score = module.exemple_factice()
    assert score["source"].startswith("modèle factice")
    assert score["precision"] == 1
    assert score["rappel"] == 1
    rapport = module.ecrire(tmp_path / "detecteurs.md")
    texte = rapport.read_text(encoding="utf-8")
    assert "Mesure réelle : aucune" in texte
    assert "modèle factice" in texte
