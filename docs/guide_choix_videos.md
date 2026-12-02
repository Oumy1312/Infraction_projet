# Choisir des vidéos existantes

Nous ne filmons pas. Les scènes de test viennent de vidéos déjà publiées, libres de droits ou sous une licence qui autorise cet usage.

## Où chercher

- Wikimedia Commons, licence indiquée sur la page du fichier.
- Pexels, Pixabay, ou une autre banque qui affiche une licence libre, si la page le dit explicitement.
- Une vidéo dont la licence n'est pas écrite sur la page ne se télécharge pas.

On note chaque fichier dans `data/test_scenes/videos.csv` avant de l'utiliser : fichier, source, lien, licence, auteur, date de téléchargement, durée, résolution, remarque.

## Ce qui sert à la calibration

Une caméra fixe, un seul plan, le feu et la ligne d'arrêt visibles. `scripts/15_check_video.py` donne la résolution, la cadence, la durée, les coupures de plan et le mouvement global. Le verdict est « utilisable », « douteux » ou « inutilisable ». Une vidéo trop courte, trop petite, coupée ou filmée en marchant ne sert pas de référence.

L'image proposée par le script est celle à ouvrir dans l'interface pour placer la ligne d'arrêt et la zone du feu. Si le feu fait moins de 20 px de haut, l'interface l'affiche.

## Ce qui ne se fait pas

Pas de tournage. Pas de vidéo dont les personnes ou les plaques seraient publiées sans floutage. Le floutage des visages n'est pas disponible : il demanderait un modèle pré-entraîné, et ce dépôt n'en charge pas. Les plaques dont la boîte est connue peuvent être floutées.
