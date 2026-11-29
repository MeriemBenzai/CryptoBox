import random
import pytest
from cryptobox.core.alphabet import ALPHABET
from cryptobox.core.ciphers.substitution import SubstitutionCipher, random_key
from cryptobox.core.errors import InvalidKeyError
from cryptobox.core.validation import diagnose_substitution_key

cipher = SubstitutionCipher()
KEY = "QWERTYUIOPASDFGHJKLZXCVBNM"


def test_statement_example():
    assert cipher.encrypt("ATTAQUE", KEY).text == "QZZQJXT"
    assert cipher.decrypt("QZZQJXT", KEY).text == "ATTAQUE"


def test_full_alphabet_maps_to_key():
    assert cipher.encrypt(ALPHABET, KEY).text == KEY


def test_roundtrip_random_keys():
    rng = random.Random(2)
    for _ in range(100):
        key = random_key()
        msg = "".join(rng.choice(ALPHABET) for _ in range(rng.randint(1, 80)))
        assert cipher.decrypt(cipher.encrypt(msg, key).text, key).text == msg


@pytest.mark.parametrize("key", [
    "", "ABC", KEY[:-1], KEY + "A", "A" * 26, KEY.lower(), KEY[:-1] + "1",
])
def test_invalid_keys(key):
    with pytest.raises(InvalidKeyError):
        cipher.encrypt("ABC", key)


def test_diagnosis_details():
    d = diagnose_substitution_key("AAB1")
    assert d.duplicates == ("A",) and d.invalid == ("1",) and not d.is_valid
    assert "C" in d.missing
    assert diagnose_substitution_key(KEY).is_valid


def test_random_key_is_valid():
    assert diagnose_substitution_key(random_key()).is_valid
