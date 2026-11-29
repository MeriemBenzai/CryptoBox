"""Force brute de César : teste les 25 clés et classe les candidats par lisibilité."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from ..ciphers.caesar import shift
from ..models import Step
from ..validation import validate_message
from .scoring import score_text


@dataclass(frozen=True)
class Candidate:
    key: int
    text: str
    score: float


def brute_force_caesar(
    ciphertext: str,
    postprocess: Callable[[str], str] | None = None,
    scorer: Callable[[str], float] = score_text,
) -> list[Candidate]:
    """Retourne les 25 candidats triés du plus au moins lisible.

    `postprocess` permet de retirer d'autres couches *avant* d'évaluer la
    lisibilité (cas où César n'est pas la dernière couche à retirer).
    """
    validate_message(ciphertext)
    candidates = []
    for k in range(1, 26):
        text = shift(ciphertext, -k)
        if postprocess is not None:
            text = postprocess(text)
        candidates.append(Candidate(k, text, scorer(text)))
    candidates.sort(key=lambda c: -c.score)
    return candidates


def is_decisive(candidates: list[Candidate], margin: float = 0.3) -> bool:
    """Vrai si la meilleure candidate se détache nettement de la deuxième."""
    return len(candidates) < 2 or candidates[0].score - candidates[1].score >= margin


def describe_bruteforce(candidates: list[Candidate]) -> tuple[Step, ...]:
    best = candidates[0]
    verdict = "nette" if is_decisive(candidates) else "incertaine (message court ?)"
    return (
        Step("Méthode", "Les 25 clés possibles sont testées. Chaque texte reçoit un score de "
                        "lisibilité (fréquence des lettres et bigrammes du français)."),
        Step("Résultat", f"Meilleure candidate : k = {best.key} (victoire {verdict}).\n"
                         f"Score {best.score:.2f} contre {candidates[1].score:.2f} pour la suivante."),
    )
