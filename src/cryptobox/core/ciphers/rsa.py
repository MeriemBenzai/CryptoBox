"""RSA jouet, codé à la main (sans pow(m, e, n) ni bibliothèque RSA).

Conventions du TP 3 : A = 0 … Z = 25, chaque lettre est chiffrée seule, il faut n > 25.
"""
from __future__ import annotations

from dataclasses import dataclass

from ..alphabet import ALPHABET, SIZE, to_index, to_letter
from ..errors import InvalidKeyError, InvalidMessageError
from ..models import CipherResult, Step
from .base import Cipher


@dataclass(frozen=True)
class RsaKeys:
    p: int
    q: int
    n: int
    phi: int
    e: int
    d: int


def power_mod(m: int, e: int, n: int) -> int:
    r = 1
    for _ in range(e):
        r = (r * m) % n
    return r


def is_valid_e(e: int, phi: int) -> bool:
    return all(not (e % k == 0 and phi % k == 0) for k in range(2, e + 1))


def find_d(e: int, phi: int) -> int:
    d = 1
    while (e * d) % phi != 1:
        d += 1
    return d


def make_keys(p: int, q: int, e: int) -> RsaKeys:
    n = p * q
    phi = (p - 1) * (q - 1)
    if n <= 25:
        raise InvalidKeyError(f"n = {n} est trop petit : il faut n > 25.")
    if e < 2 or not is_valid_e(e, phi):
        raise InvalidKeyError(f"e = {e} n'est pas valable : il partage un diviseur avec φ = {phi}.")
    return RsaKeys(p, q, n, phi, e, find_d(e, phi))


def factor(n: int) -> tuple[int, int]:
    k = 2
    while k * k <= n:
        if n % k == 0:
            return k, n // k
        k += 1
    raise InvalidKeyError(f"n = {n} n'a pas de diviseur : impossible de trouver p et q.")


def crack(n: int, e: int) -> RsaKeys:
    p, q = factor(n)
    return make_keys(p, q, e)


def parse_message(message: str) -> list[int]:
    text = message.strip()
    if not text:
        raise InvalidMessageError("Le message est vide.")
    if all(c.isdigit() or c.isspace() for c in text):
        return [int(x) for x in text.split()]
    if all(c in ALPHABET for c in text):
        return [to_index(c) for c in text]
    raise InvalidMessageError("Entrez un mot (lettres A–Z) ou des nombres séparés par des espaces.")


def parse_ints(*values: str) -> list[int]:
    try:
        return [int(v.strip()) for v in values]
    except ValueError:
        raise InvalidKeyError("Chaque champ de clé doit contenir un nombre entier.") from None


def as_word(numbers: list[int]) -> str:
    if all(0 <= x < SIZE for x in numbers):
        return "".join(to_letter(x) for x in numbers)
    return " ".join(map(str, numbers))


def apply(numbers: list[int], exponent: int, n: int) -> list[int]:
    for x in numbers:
        if x >= n:
            raise InvalidMessageError(f"Le nombre {x} doit être plus petit que n = {n}.")
    return [power_mod(x, exponent, n) for x in numbers]


def key_steps(keys: RsaKeys) -> list[Step]:
    return [
        Step("Clés", f"n = {keys.p} × {keys.q} = {keys.n}   ·   "
                     f"φ = ({keys.p} − 1) × ({keys.q} − 1) = {keys.phi}"),
        Step("Exposant privé d", f"({keys.e} × d) mod {keys.phi} = 1  →  d = {keys.d}"),
    ]


def detail(source: list[int], result: list[int], exponent: int, n: int) -> Step:
    lines = [f"{s}^{exponent} mod {n} = {r}" for s, r in zip(source, result)]
    return Step("Nombre par nombre", "\n".join(lines))


class RsaCipher(Cipher):
    slug = "rsa"
    name = "RSA jouet"
    description = ("Chiffrement à clé publique : c = m^e mod n, m = c^d mod n. "
                   "Chaque lettre (A = 0 … Z = 25) est chiffrée seule.")
    key_label = "p, q, e"
    key_hint = "Deux nombres premiers p et q (n = p × q > 25) et un exposant e."

    def validate_key(self, key) -> RsaKeys:
        p, q, e = parse_ints(*key)
        return make_keys(p, q, e)

    def encrypt(self, message: str, key) -> CipherResult:
        keys = self.validate_key(key)
        source = parse_message(message)
        result = apply(source, keys.e, keys.n)
        text = " ".join(map(str, result))
        return CipherResult(text, (*key_steps(keys), detail(source, result, keys.e, keys.n)))

    def decrypt(self, message: str, key) -> CipherResult:
        n, d = parse_ints(*key)
        source = parse_message(message)
        result = apply(source, d, n)
        return CipherResult(as_word(result), (detail(source, result, d, n),))

    def crack(self, message: str, key) -> CipherResult:
        n, e = parse_ints(*key)
        keys = crack(n, e)
        source = parse_message(message)
        result = apply(source, keys.d, keys.n)
        steps = (Step("Factorisation", f"On essaie 2, 3, 4… : {n} = {keys.p} × {keys.q}"),
                 *key_steps(keys), detail(source, result, keys.d, keys.n))
        return CipherResult(as_word(result), steps, {"keys": keys})
