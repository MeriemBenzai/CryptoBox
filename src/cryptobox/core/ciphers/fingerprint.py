"""Comparaison d'empreintes digitales : vérifier (1 contre 1) et identifier (1 contre N)."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2

from ..errors import CryptoBoxError
from ..models import CipherResult, Step
from .base import Cipher

THRESHOLD = 0.60
EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp"}
DATABASE = Path(__file__).resolve().parents[4] / "enquete"


def load(path):
    image = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE) if path else None
    if image is None:
        raise CryptoBoxError(f"Image illisible : {Path(path).name}" if path else "Choisissez d'abord une image.")
    return cv2.resize(image, None, fx=0.5, fy=0.5)


def score(trace, print_) -> float:
    """Programme de l'énoncé : meilleure ressemblance du centre de la trace, tournée de −60° à 60°."""
    h, w = trace.shape
    best = -1.0
    for angle in range(-60, 61, 3):
        m = cv2.getRotationMatrix2D((w/2, h/2), angle, 1)
        center = cv2.warpAffine(trace, m, (w, h), borderMode=cv2.BORDER_REPLICATE)[h//4:3*h//4, w//4:3*w//4]
        if any(c > p for c, p in zip(center.shape, print_.shape)):
            raise CryptoBoxError("L'empreinte est plus petite que la trace : inversez les deux images.")
        best = max(best, float(cv2.matchTemplate(print_, center, cv2.TM_CCOEFF_NORMED).max()))
    return best


class FingerprintCipher(Cipher):
    slug = "fingerprint"
    name = "Empreintes digitales"
    description = ("Compare une trace de doigt avec une empreinte, ou avec toute une base. "
                   "Au-dessus du seuil choisi, c'est le même doigt.")
    key_label = ""
    key_hint = ""

    def validate_key(self, key) -> None:
        return None

    def encrypt(self, message, key) -> CipherResult:
        """Vérifier : key = (empreinte, seuil) ; la trace `message` vient-elle du même doigt ?"""
        path, threshold = key
        s = score(load(message), load(path))
        return CipherResult("MÊME DOIGT" if s > threshold else "DOIGTS DIFFÉRENTS",
                            (Step("Score", f"{s:.3f} (seuil {threshold:.2f})"),), {"score": s})

    def decrypt(self, message, key) -> CipherResult:
        """Identifier : key = (dossier, seuil) ; à quelle empreinte appartient la trace `message` ?"""
        path, threshold = key
        trace, folder = load(message), Path(path)
        files = [f for f in sorted(folder.glob("*")) if f.suffix.lower() in EXTENSIONS]
        if not files:
            raise CryptoBoxError(f"Aucune empreinte dans le dossier {folder}")
        with ThreadPoolExecutor() as pool:
            scores = pool.map(lambda f: score(trace, load(f)), files)
            ranking = sorted(zip(scores, (f.stem for f in files)), reverse=True)
        best, name = ranking[0]
        table = "\n".join(f"{i:>2}. {s:.3f}  {n}" for i, (s, n) in enumerate(ranking, 1))
        return CipherResult(name if best > threshold else "INCONNU",
                            (Step(f"Scores des {len(files)} empreintes (seuil {threshold:.2f})", table),),
                            {"score": best})
