# tests_ai_code_only/test_validators_code_only.py
import pytest

import validators


# ---------- is_valid_email: ердийн тохиолдол ----------

@pytest.mark.parametrize("email", [
    "user@example.com",
    "john.doe@mail.org",
    "a@b",
    "name+tag@domain.mn",
])
def test_is_valid_email_valid(email):
    assert validators.is_valid_email(email) is True


# ---------- is_valid_email: сөрөг тохиолдол ----------

@pytest.mark.parametrize("email", [
    "userexample.com",
    "plainstring",
    "",
])
def test_is_valid_email_missing_at(email):
    assert validators.is_valid_email(email) is False


def test_is_valid_email_test_com_domain_rejected():
    assert validators.is_valid_email("user@test.com") is False


# ---------- is_valid_email: зааг тохиолдол ----------

def test_is_valid_email_only_at_sign():
    # Одоогийн код "@" агуулсан л бол хүчинтэйд тооцно
    assert validators.is_valid_email("@") is True


def test_is_valid_email_empty_local_part_with_test_com():
    assert validators.is_valid_email("@test.com") is False


def test_is_valid_email_test_com_as_subdomain_is_allowed():
    # endswith("@test.com") нь зөвхөн яг энэ төгсгөлийг шалгана
    assert validators.is_valid_email("user@mail.test.com") is True


def test_is_valid_email_test_com_prefix_not_rejected():
    assert validators.is_valid_email("user@test.com.mn") is True


def test_is_valid_email_test_com_case_sensitive():
    # Том жижиг үсгийг ялгадаг тул TEST.COM хоригдохгүй
    assert validators.is_valid_email("user@TEST.COM") is True


def test_is_valid_email_multiple_at_signs():
    assert validators.is_valid_email("a@b@c.com") is True


# ---------- password_strength: ердийн тохиолдол ----------

def test_password_strength_weak_short():
    assert validators.password_strength("abc123") == "weak"


def test_password_strength_strong_alpha_and_digit():
    assert validators.password_strength("abcdefg1") == "strong"


def test_password_strength_medium_only_letters():
    assert validators.password_strength("abcdefgh") == "medium"


def test_password_strength_medium_only_digits():
    assert validators.password_strength("12345678") == "medium"


# ---------- password_strength: зааг тохиолдол ----------

def test_password_strength_length_7_is_weak():
    assert validators.password_strength("abcde12") == "weak"


def test_password_strength_length_8_is_not_weak():
    assert validators.password_strength("abcde123") == "strong"


def test_password_strength_empty_is_weak():
    assert validators.password_strength("") == "weak"


def test_password_strength_short_but_mixed_is_weak():
    # Урт нь 8-аас бага бол үсэг, тоо хоёулаа байсан ч weak
    assert validators.password_strength("a1") == "weak"


@pytest.mark.parametrize("pw", ["!!!!!!!!", "........", "        "])
def test_password_strength_only_symbols_is_medium(pw):
    # 8+ тэмдэгт боловч үсэг, тоо байхгүй
    assert validators.password_strength(pw) == "medium"


def test_password_strength_symbols_with_digit_only_is_medium():
    assert validators.password_strength("!!!!!!!1") == "medium"


def test_password_strength_symbols_with_letter_only_is_medium():
    assert validators.password_strength("!!!!!!!a") == "medium"


def test_password_strength_unicode_letters_and_digit():
    # str.isalpha() нь кирилл үсгийг үсэг гэж тооцдог
    assert validators.password_strength("нууцүг12") == "strong"


def test_password_strength_long_strong():
    assert validators.password_strength("a1" * 50) == "strong"


# ---------- password_strength: сөрөг тохиолдол ----------

@pytest.mark.parametrize("bad", [None, 12345678])
def test_password_strength_non_string_raises(bad):
    with pytest.raises(TypeError):
        validators.password_strength(bad)


def test_is_valid_email_none_raises():
    with pytest.raises(TypeError):
        validators.is_valid_email(None)
