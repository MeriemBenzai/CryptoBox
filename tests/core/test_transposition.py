import random
import pytest
from cryptobox.core.alphabet import ALPHABET
from cryptobox.core.ciphers.transposition import (
    TranspositionCipher, column_order, column_ranks)
from cryptobox.core.errors import InvalidKeyError, InvalidMessageError

cipher = TranspositionCipher()


def test_statement_example():
    assert cipher.encrypt("RENDEZVOUSAMIDI", "PORTE").text == "ESIEVMRZANOIDUD"
    assert cipher.decrypt("ESIEVMRZANOIDUD", "PORTE").text == "RENDEZVOUSAMIDI"


def test_ranks_simple():
    assert column_ranks("PORTE") == (3, 2, 4, 5, 1)


def test_repeated_letters_left_to_right():
    assert column_ranks("BAB") == (2, 1, 3)
    assert column_order("BAB") == (1, 0, 2)
    assert cipher.encrypt("ABCDEF", "BAB").text == "BEADCF"
    assert column_ranks("AA") == (1, 2)


def test_last_row_padded_with_x():
    # 3 lettres, 2 colonnes -> dernière ligne "CX"
    result = cipher.encrypt("ABC", "AA")
    assert result.text == "ACBX"
    assert result.extra["layout"].rows == ("AB", "CX")
    assert result.extra["layout"].padding == 1


def test_exact_fill_no_padding():
    assert cipher.encrypt("ABCD", "BA").extra["layout"].padding == 0


def test_roundtrip_all_lengths_and_keywords():
    rng = random.Random(3)
    for _ in range(300):
        key = "".join(rng.choice(ALPHABET[:6]) for _ in range(rng.randint(1, 9)))  # beaucoup de répétitions
        msg = "".join(rng.choice(ALPHABET) for _ in range(rng.randint(1, 70)))
        enc = cipher.encrypt(msg, key).text
        n = len(key)
        assert len(enc) % n == 0
        padded = msg + "X" * (-len(msg) % n)
        assert cipher.decrypt(enc, key).text == padded


def test_decrypt_requires_multiple_of_keyword_length():
    with pytest.raises(InvalidMessageError):
        cipher.decrypt("ABCDE", "ABC")


@pytest.mark.parametrize("key", ["", "porte", "PO RTE", "É"])
def test_invalid_keywords(key):
    with pytest.raises(InvalidKeyError):
        cipher.encrypt("ABC", key)
