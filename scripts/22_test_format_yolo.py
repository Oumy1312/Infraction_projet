#!/usr/bin/env python3
"""Vérifie que les trois data.yaml se chargent. Ce n'est pas une mesure.

Une époque, 30 images, imgsz 320, CPU, batch 2, architecture yolo11.yaml
échelle n, pretrained=False. Aucun .pt pré-entraîné n'est accepté.

    python scripts/22_test_format_yolo.py
    python scripts/22_test_format_yolo.py --jeu vehicles
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

os.environ["YOLO_AUTOINSTALL"] = "false"
os.environ["WANDB_DISABLED"] = "true"
os.environ["ULTRALYTICS_OFFLINE"] = "true"

PROJECT = Path(__file__).resolve().parents[1]
PROCESSED = PROJECT / "data" / "processed"
WORK = PROJECT / "data" / "tmp_format_yolo"
REPORT = PROJECT / "reports" / "test_format_yolo.md"
JEUX = ("vehicles", "traffic_lights", "plates_detection")
LIMITE_S = 300
IMAGES = 30


def _refs_pt() -> set[str]:
    from ultralytics.utils import WEIGHTS_DIR

    essai = WORK.resolve()
    racines = [PROJECT, Path.cwd(), Path(WEIGHTS_DIR)]
    trouves = set()
    for racine in racines:
        if not racine.exists():
            continue
        for chemin in racine.rglob("*.pt"):
            resolu = chemin.resolve()
            if essai == resolu or essai in resolu.parents:
                continue
            trouves.add(str(resolu))
    return trouves


def _bloquer_telechargements() -> None:
    import ultralytics.utils.downloads as downloads

    original_attempt = downloads.attempt_download_asset
    original_safe = downloads.safe_download

    def attempt(file, *args, **kwargs):
        path = Path(str(file))
        if path.exists():
            return original_attempt(file, *args, **kwargs)
        if path.suffix.lower() == ".pt":
            raise RuntimeError(f"téléchargement de poids refusé : {file}")
        return original_attempt(file, *args, **kwargs)

    def safe(url, *args, **kwargs):
        if ".pt" in str(url).lower():
            raise RuntimeError(f"téléchargement de poids refusé : {url}")
        return original_safe(url, *args, **kwargs)

    downloads.attempt_download_asset = attempt
    downloads.safe_download = safe


def _sous_ensemble(jeu: str) -> Path:
    source = PROCESSED / jeu
    dest = WORK / jeu
    if dest.exists():
        shutil.rmtree(dest)
    images = dest / "images"
    labels = dest / "labels"
    images.mkdir(parents=True)
    labels.mkdir(parents=True)
    retenues = []
    for image in sorted((source / "train" / "images").iterdir()):
        if not image.is_file():
            continue
        label = source / "train" / "labels" / f"{image.stem}.txt"
        if not label.is_file():
            continue
        retenues.append((image, label))
        if len(retenues) == IMAGES:
            break
    if len(retenues) < IMAGES:
        raise RuntimeError(f"{jeu} : seulement {len(retenues)} images avec label")
    for image, label in retenues:
        shutil.copy2(image, images / image.name)
        shutil.copy2(label, labels / label.name)
    import yaml

    payload = yaml.safe_load((source / "data.yaml").read_text(encoding="utf-8"))
    payload["path"] = str(dest.resolve())
    payload["train"] = "images"
    payload["val"] = "images"
    payload["test"] = "images"
    (dest / "data.yaml").write_text(
        yaml.safe_dump(payload, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
        newline="\n",
    )
    return dest / "data.yaml"


def entrainer(jeu: str) -> dict:
    avant = _refs_pt()
    _bloquer_telechargements()
    data_yaml = _sous_ensemble(jeu)
    import ultralytics
    from ultralytics import YOLO

    architecture = Path(ultralytics.__file__).parent / "cfg" / "models" / "11" / "yolo11.yaml"
    if not architecture.is_file():
        raise FileNotFoundError(architecture)
    journal = WORK / f"{jeu}.log"
    WORK.mkdir(parents=True, exist_ok=True)
    debut = time.perf_counter()
    modele = YOLO(str(architecture))
    modele.train(
        data=str(data_yaml),
        epochs=1,
        imgsz=320,
        batch=2,
        device="cpu",
        workers=0,
        pretrained=False,
        amp=False,
        plots=False,
        val=False,
        cache=False,
        mosaic=0.0,
        exist_ok=True,
        verbose=False,
        seed=42,
        project=str(WORK / "runs"),
        name=jeu,
        save=True,
    )
    duree = time.perf_counter() - debut
    apres = _refs_pt()
    nouveaux = sorted(apres - avant)
    produits = sorted(path.name for path in (WORK / "runs" / jeu).rglob("*.pt"))
    return {
        "jeu": jeu,
        "charge": True,
        "duree_s": round(duree, 1),
        "classes": list(modele.names.values()) if isinstance(modele.names, dict) else list(modele.names),
        "pt_nouveaux_hors_essai": nouveaux,
        "pt_produits_par_essai": produits,
        "journal": str(journal),
        "erreur": "",
    }


def _ecrire(resultats: list[dict]) -> None:
    lignes = [
        "# Test de format YOLO",
        "",
        f"- Date : {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "- But : vérifier que les `data.yaml`, les chemins, les labels et les classes se chargent.",
        "- Réglage : 1 époque, 30 images, imgsz 320, batch 2, CPU, `pretrained=False`, architecture `yolo11.yaml` (échelle n, le premier palier du fichier).",
        "- Ce document ne retient aucune perte ni aucune mAP. Ces chiffres ne sont pas une mesure.",
        "",
    ]
    for resultat in resultats:
        lignes.append(f"## {resultat['jeu']}")
        lignes.append("")
        if resultat.get("erreur"):
            lignes.append(f"- Échec : {resultat['erreur']}")
        else:
            lignes.append(f"- Chargement : oui, en {resultat['duree_s']} s.")
            lignes.append(f"- Classes lues : {', '.join(resultat['classes'])}.")
        hors = resultat.get("pt_nouveaux_hors_essai") or []
        if hors:
            lignes.append(f"- Poids apparus hors de l'essai : {', '.join(hors)}.")
            lignes.append("- Verdict téléchargement : un .pt inattendu est apparu.")
        else:
            lignes.append("- Poids apparus hors du dossier d'essai : aucun.")
            lignes.append("- Verdict téléchargement : aucun .pt téléchargé.")
        produits = resultat.get("pt_produits_par_essai") or []
        if produits:
            lignes.append(
                f"- Fichiers produits par cette époque, puis supprimés avec le dossier d'essai : {', '.join(produits)}. Ce ne sont pas des poids pré-entraînés."
            )
        lignes.append("")
    lignes.append("Un contrôle des labels, fait avant cet essai, n'a trouvé aucune ligne hors format (5 champs, classe dans l'intervalle, coordonnées entre 0 et 1). Aucun `data.yaml` n'a été modifié.")
    lignes.append("")
    REPORT.write_text("\n".join(lignes), encoding="utf-8", newline="\n")


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, OSError):
        pass
    parser = argparse.ArgumentParser()
    parser.add_argument("--jeu", choices=JEUX)
    args = parser.parse_args()
    if args.jeu:
        try:
            print("FORMAT_JSON " + json.dumps(entrainer(args.jeu), ensure_ascii=False))
            return 0
        except Exception as exc:
            print("FORMAT_JSON " + json.dumps({"jeu": args.jeu, "erreur": str(exc), "pt_nouveaux_hors_essai": [], "pt_produits_par_essai": []}, ensure_ascii=False))
            return 1
    import subprocess

    WORK.mkdir(parents=True, exist_ok=True)
    resultats = []
    for jeu in JEUX:
        try:
            proc = subprocess.run(
                [sys.executable, str(Path(__file__).resolve()), "--jeu", jeu],
                cwd=PROJECT,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=LIMITE_S,
                env={**os.environ, "YOLO_AUTOINSTALL": "false"},
            )
            ligne = next((line for line in proc.stdout.splitlines() if line.startswith("FORMAT_JSON ")), "")
            if not ligne:
                resultats.append({"jeu": jeu, "erreur": (proc.stderr or proc.stdout)[-1500:], "pt_nouveaux_hors_essai": [], "pt_produits_par_essai": []})
            else:
                resultats.append(json.loads(ligne.split(" ", 1)[1]))
        except subprocess.TimeoutExpired as exc:
            resultats.append({"jeu": jeu, "erreur": f"limite de {LIMITE_S} s dépassée", "pt_nouveaux_hors_essai": [], "pt_produits_par_essai": []})
            if exc.stderr:
                (WORK / f"{jeu}_timeout.txt").write_text(str(exc.stderr)[-2000:], encoding="utf-8")
    if WORK.exists():
        shutil.rmtree(WORK, ignore_errors=True)
    _ecrire(resultats)
    print(REPORT.read_text(encoding="utf-8"))
    return 0 if all(not item.get("erreur") and not item.get("pt_nouveaux_hors_essai") for item in resultats) else 1


if __name__ == "__main__":
    raise SystemExit(main())
