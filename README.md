# Matrice, secret et sécurité : une approche algébrique du partage d'information

Projet réalisé dans le cadre de mon TIPE (CPGE MPI, 2025–2026) autour des mécanismes mathématiques et algorithmiques de partage de secrets, combinés au chiffrement XOR et à la stéganographie.

## Structure du dépôt
- `Algebre_secret.py` : implémentation orientée objet des schémas de partage de secret de **Shamir** (interpolation de Lagrange) et de **Blakley** (résolution matricielle / pivot de Gauss modulaire, matrices de Vandermonde et de Pascal).
- `steganographie.py` : chiffrement/déchiffrement **XOR**, dissimulation et extraction **LSB** (canal vert) dans une image RGB, et calcul des métriques de dégradation (**MSE** et **PSNR**).
- `main.py` : script de démonstration complet (partage d'un message texte via Blakley, sécurisation d'une part par XOR, dissimulation dans une image, validation par PSNR et reconstruction du secret).
- `presentation_tipe.pdf` : diaporama de présentation du TIPE (démarche, démonstration de l'isomorphisme et résultats visuels).

## Prérequis
- Python 3
- Bibliothèques : `numpy`, `pillow` (et `matplotlib` si vous souhaitez réactiver la fenêtre de comparaison visuelle)

## Utilisation
```bash
pip install numpy pillow
python main.py
