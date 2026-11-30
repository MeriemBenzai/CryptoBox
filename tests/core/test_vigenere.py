import random
import string

import pytest
from cryptobox.core.analysis.vigenere_breaker import (break_unknown_length, break_with_length,
                                                      index_of_coincidence, split_columns)
from cryptobox.core.ciphers.vigenere import VigenereCipher, letters_only, normalize, vigenere
from cryptobox.core.errors import InvalidKeyError, InvalidMessageError

cipher = VigenereCipher()
rng = random.Random()


def random_key(length: int) -> str:
    return "".join(rng.choice(string.ascii_uppercase) for _ in range(length))

FRENCH = (
    "La cryptographie est l'art de proteger des messages en les rendant illisibles pour "
    "toute personne qui ne possede pas la cle. Pendant des siecles, le chiffre de Vigenere "
    "a ete considere comme indechiffrable, au point qu'on le surnommait le chiffre "
    "indechiffrable. Il a pourtant ete casse au dix-neuvieme siecle par Charles Babbage puis "
    "par Friedrich Kasiski, qui ont remarque que la repetition de la cle laissait des traces "
    "dans le texte chiffre. Si l'on connait la longueur de la cle, chaque colonne de lettres "
    "devient un simple chiffre de Cesar, et il suffit alors de regarder quelle lettre revient "
    "le plus souvent : en francais, c'est presque toujours la lettre E. Cette idee, tres simple, "
    "montre qu'un systeme de chiffrement ne doit jamais reposer sur le secret de sa methode, "
    "mais uniquement sur le secret de sa cle. C'est le principe enonce par Auguste Kerckhoffs "
    "en mille huit cent quatre-vingt-trois, et il reste vrai aujourd'hui pour les algorithmes "
    "modernes comme AES, qui sont publics, etudies par des milliers de chercheurs, et dont la "
    "securite repose entierement sur la cle choisie par l'utilisateur. Les entreprises qui "
    "stockent des donnees personnelles, par exemple des dossiers medicaux de patients, doivent "
    "donc chiffrer ces donnees avec une bibliotheque reconnue et surtout proteger leurs cles, "
    "car une cle laissee dans le code source ou publiee sur internet rend tout le chiffrement "
    "inutile, meme si l'algorithme utilise est parfaitement solide et bien concu."
)


def test_statement_examples():
    assert cipher.encrypt("ATTAQUE A L'AUBE", "CLE").text == "CEXCBYG L P'CFFG"
    assert cipher.encrypt("LA CLE, 14H", "TP").text == "EP VAX, 14W"
    assert cipher.decrypt("CEXCBYG L P'CFFG", "CLE").text == "ATTAQUE A L'AUBE"
    assert cipher.decrypt("EP VAX, 14W", "TP").text == "LA CLE, 14H"


def test_normalization():
    assert normalize("Clé à l'école") == "CLE A L'ECOLE"
    assert normalize("cœur, 12 €") == "COEUR, 12 €"
    assert cipher.encrypt("clé", "cle").text == cipher.encrypt("CLE", "CLE").text


def test_key_only_advances_on_letters():
    assert vigenere("A A", "BC", +1) == "B C"
    assert vigenere("A,1A", "BC", +1) == "B,1C"


def test_roundtrip_free_text():
    plain = normalize(FRENCH)
    for key in (random_key(n) for n in range(1, 12)):
        assert cipher.decrypt(cipher.encrypt(FRENCH, key).text, key).text == plain


@pytest.mark.parametrize("key", ["", "   ", "CL3", "C-E"])
def test_invalid_keys(key):
    with pytest.raises(InvalidKeyError):
        cipher.encrypt("ABC", key)


def test_message_without_letters():
    with pytest.raises(InvalidMessageError):
        cipher.encrypt("123 !", "CLE")


def test_split_columns():
    assert split_columns("ABCDEFG", 3) == ["ADG", "BE", "CF"]


def test_index_of_coincidence():
    assert index_of_coincidence("AAAA") == 1.0
    assert index_of_coincidence(letters_only(FRENCH)) > 0.065


@pytest.mark.parametrize("length", range(2, 11))
def test_break_with_known_length(length):
    key = random_key(length)
    ciphertext = cipher.encrypt(FRENCH, key).text
    result = break_with_length(ciphertext, len(key))
    assert result.key == key
    assert result.plaintext == normalize(FRENCH)


@pytest.mark.parametrize("length", range(2, 11))
def test_break_unknown_length(length):
    key = random_key(length)
    while any(key == key[:d] * (length // d) for d in range(1, length) if length % d == 0):
        key = random_key(length)
    ciphertext = cipher.encrypt(FRENCH, key).text
    result, trials = break_unknown_length(ciphertext)
    assert result.key == key
    assert [t.length for t in trials] == list(range(2, 11))
