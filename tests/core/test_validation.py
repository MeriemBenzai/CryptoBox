import pytest
from cryptobox.core.errors import InvalidKeyError, InvalidMessageError
from cryptobox.core.validation import (
    clean_text, find_invalid_char, validate_caesar_key, validate_message)


def test_clean_text():
    assert clean_text("Été, à Paris !") == "ETEAPARIS"


def test_find_invalid_char():
    assert find_invalid_char("ABC") is None
    assert find_invalid_char("AB C") == (2, " ")


def test_error_mentions_position():
    with pytest.raises(InvalidMessageError, match="position 3"):
        validate_message("ABé")


def test_caesar_key_parsing():
    assert validate_caesar_key(" 27 ") == 1
    assert validate_caesar_key(-1) == 25
    with pytest.raises(InvalidKeyError):
        validate_caesar_key(True)


@pytest.mark.parametrize("message, label", [("AB CD", "espace"), ("AB\nCD", "retour à la ligne")])
def test_error_names_whitespace(message, label):
    with pytest.raises(InvalidMessageError, match=label):
        validate_message(message)
