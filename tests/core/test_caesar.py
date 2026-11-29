import random
import pytest
from cryptobox.core.alphabet import ALPHABET
from cryptobox.core.analysis.bruteforce import brute_force_caesar, is_decisive
from cryptobox.core.ciphers.caesar import CaesarCipher
from cryptobox.core.errors import InvalidKeyError, InvalidMessageError

cipher = CaesarCipher()


def test_statement_example():
    assert cipher.encrypt("BONJOUR", 3).text == "ERQMRXU"
    assert cipher.decrypt("ERQMRXU", 3).text == "BONJOUR"


def test_wraparound_and_modulo():
    assert cipher.encrypt("XYZ", 3).text == "ABC"
    assert cipher.encrypt("ABC", 29).text == cipher.encrypt("ABC", 3).text
    assert cipher.encrypt("ABC", -1).text == "ZAB"
    assert cipher.encrypt("HELLO", 0).text == "HELLO"


def test_roundtrip_random():
    rng = random.Random(1)
    for _ in range(200):
        msg = "".join(rng.choice(ALPHABET) for _ in range(rng.randint(1, 60)))
        k = rng.randint(-40, 40)
        assert cipher.decrypt(cipher.encrypt(msg, k).text, k).text == msg


@pytest.mark.parametrize("msg", ["", "bonjour", "BON JOUR", "ÉTÉ", "A1"])
def test_invalid_messages(msg):
    with pytest.raises(InvalidMessageError):
        cipher.encrypt(msg, 3)


@pytest.mark.parametrize("key", ["", "abc", "3.5", None])
def test_invalid_keys(key):
    with pytest.raises(InvalidKeyError):
        cipher.encrypt("ABC", key)


def test_bruteforce_finds_key():
    plain = "NOUSAVONTROUVELEMESSAGECACHEDANSLEVIEUXCHATEAU"
    for k in (1, 7, 13, 25):
        ranking = brute_force_caesar(cipher.encrypt(plain, k).text)
        assert len(ranking) == 25
        assert ranking[0].key == k and ranking[0].text == plain
        assert is_decisive(ranking)


def test_bruteforce_with_postprocess():
    plain = "LESCHATSDORMENTSURLETOIT"
    reverse = lambda s: s[::-1]
    ciphertext = cipher.encrypt(reverse(plain), 9).text
    ranking = brute_force_caesar(ciphertext, postprocess=reverse)
    assert ranking[0].key == 9 and ranking[0].text == plain
