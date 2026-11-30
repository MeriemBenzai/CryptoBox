"""Casseur de Vigenère (partie B du TP 2).

Longueur de clé L connue :
1. on ne garde que les lettres du chiffré ;
2. on découpe en L colonnes (lettres 1, 1+L, 1+2L… dans la colonne 1, etc.) ;
3. chaque colonne est un simple César : sa lettre la plus fréquente est un E chiffré ;
4. décalage = cette lettre − E (mod 26) → lettre de clé de rang décalage ;
5. on assemble les L lettres et on déchiffre pour vérifier.

Longueur inconnue (bonus) : on essaie L = 2 à 10, on casse avec chaque L et on note la
lisibilité du texte obtenu (fréquences des lettres et bigrammes du français, cf. scoring.py).
Une bonne longueur (ou un de ses multiples) donne du français, les autres du charabia :
on retient la plus petite L dont le score est au niveau du meilleur. L'indice de coïncidence
(IC) moyen des colonnes est affiché en complément (≈ 0,078 en français, ≈ 0,038 au hasard).
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from ..alphabet import ALPHABET, SIZE, to_index, to_letter
from ..errors import CryptoBoxError
from ..ciphers.vigenere import letters_only, vigenere
from ..models import Step
from .language_stats import LETTER_FREQ
from .scoring import score_text

E = to_index("E")
MIN_LENGTH, MAX_LENGTH = 2, 10
READABLE_MARGIN = 0.5  # écart de score toléré avec la meilleure longueur


@dataclass(frozen=True)
class ColumnAnalysis:
    index: int          # numéro de colonne (à partir de 1)
    size: int           # nombre de lettres dans la colonne
    top_letter: str     # lettre la plus fréquente (supposée être un E chiffré)
    top_count: int
    shift: int          # top_letter − E (mod 26)
    key_letter: str     # lettre de clé correspondante
    chi_letter: str     # lettre de clé trouvée par le test du χ² (contrôle)


@dataclass(frozen=True)
class BreakResult:
    length: int
    key: str
    plaintext: str
    columns: tuple[ColumnAnalysis, ...]

    @property
    def chi_key(self) -> str:
        return "".join(c.chi_letter for c in self.columns)


@dataclass(frozen=True)
class LengthTrial:
    length: int
    ic: float
    key: str
    score: float


def split_columns(letters: str, length: int) -> list[str]:
    """Colonne i = lettres i, i+L, i+2L… (indices à partir de 0)."""
    return [letters[i::length] for i in range(length)]


def index_of_coincidence(text: str) -> float:
    """Probabilité que deux lettres tirées au hasard dans `text` soient identiques."""
    n = len(text)
    if n < 2:
        return 0.0
    counts = Counter(text)
    return sum(c * (c - 1) for c in counts.values()) / (n * (n - 1))


def _chi_squared_shift(column: str) -> int:
    """Décalage qui rend la colonne la plus proche des fréquences du français."""
    counts = Counter(column)
    n = len(column)

    def chi(shift: int) -> float:
        total = 0.0
        for letter, pct in LETTER_FREQ.items():
            expected = n * pct / 100
            observed = counts.get(to_letter(to_index(letter) + shift), 0)
            total += (observed - expected) ** 2 / expected
        return total

    return min(range(SIZE), key=chi)


def _analyse_column(i: int, column: str) -> ColumnAnalysis:
    counts = Counter(column)
    # Lettre la plus fréquente ; à égalité, la première dans l'ordre alphabétique.
    top = max(ALPHABET, key=lambda c: (counts.get(c, 0), -to_index(c)))
    shift = (to_index(top) - E) % SIZE
    return ColumnAnalysis(i + 1, len(column), top, counts.get(top, 0), shift,
                          to_letter(shift), to_letter(_chi_squared_shift(column)))


def break_with_length(ciphertext: str, length: int) -> BreakResult:
    """Retrouve la clé quand on connaît sa longueur (méthode de la lettre la plus fréquente)."""
    if not 1 <= length <= 50:
        raise CryptoBoxError("La longueur de clé doit être comprise entre 1 et 50.")
    letters = letters_only(ciphertext)
    if len(letters) < length * 5:
        raise CryptoBoxError("Texte trop court pour une analyse de fréquences fiable.")
    columns = tuple(_analyse_column(i, col) for i, col in enumerate(split_columns(letters, length)))
    key = "".join(c.key_letter for c in columns)
    return BreakResult(length, key, vigenere(ciphertext, key, -1), columns)


def trial_lengths(ciphertext: str, lengths=range(MIN_LENGTH, MAX_LENGTH + 1)) -> list[LengthTrial]:
    """IC moyen des colonnes et clé candidate pour chaque longueur essayée."""
    letters = letters_only(ciphertext)
    trials = []
    for length in lengths:
        cols = split_columns(letters, length)
        ic = sum(index_of_coincidence(c) for c in cols) / length
        key = "".join(_analyse_column(i, c).key_letter for i, c in enumerate(cols))
        trials.append(LengthTrial(length, ic, key, score_text(vigenere(letters, key, -1))))
    return trials


def guess_length(trials: list[LengthTrial], margin: float = READABLE_MARGIN) -> int:
    """Plus petite longueur dont le texte déchiffré est aussi lisible que le meilleur."""
    best = max(t.score for t in trials)
    return next(t.length for t in trials if t.score >= best - margin)


def break_unknown_length(ciphertext: str) -> tuple[BreakResult, list[LengthTrial]]:
    trials = trial_lengths(ciphertext)
    return break_with_length(ciphertext, guess_length(trials)), trials


def describe_break(result: BreakResult, trials: list[LengthTrial] | None = None) -> tuple[Step, ...]:
    steps = []
    if trials:
        lines = [f"L = {t.length:>2}   lisibilité {t.score:6.2f}   IC {t.ic:.4f}   clé {t.key}"
                 + ("   ← retenue" if t.length == result.length else "") for t in trials]
        steps.append(Step("Recherche de la longueur (L = 2 à 10)",
                          "Plus petite L donnant un texte lisible (IC : français ≈ 0,078, hasard ≈ 0,038).\n"
                          + "\n".join(lines)))
    lines = [f"Colonne {c.index:>2} ({c.size} lettres) : la plus fréquente = {c.top_letter} ×{c.top_count}"
             f"  →  {c.top_letter} − E = {c.shift:>2}  →  {c.key_letter}" for c in result.columns]
    steps.append(Step(f"Analyse des {result.length} colonnes (lettre la plus fréquente = E chiffré)",
                      "\n".join(lines)))
    verdict = f"Clé trouvée : {result.key}"
    if result.chi_key != result.key:
        verdict += (f"\nContrôle χ² : {result.chi_key} — une colonne a un pic trompeur, "
                    "essayez aussi cette clé si le texte reste illisible.")
    else:
        verdict += "\nContrôle χ² : même clé, résultat confirmé."
    steps.append(Step("Clé", verdict))
    return tuple(steps)
