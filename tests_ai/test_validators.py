# tests_ai/test_validators.py
import pytest

import validators


# ---------------------------------------------------------------
# is_valid_email: заалт 1 - '@' яг НЭГ байх
# ---------------------------------------------------------------
@pytest.mark.parametrize("email", ["a@b.co", "user@mail.example.org", "a.b@c.co"])
def test_email_exactly_one_at_sign_is_valid(email):
    assert validators.is_valid_email(email) is True


@pytest.mark.parametrize("email", ["ab.co", "abc", "a.b.c"])
def test_email_without_at_sign_is_invalid(email):
    assert validators.is_valid_email(email) is False


@pytest.mark.parametrize("email", ["a@@b.co", "a@b@c.co", "@@b.co", "a@b.co@"])
def test_email_with_multiple_at_signs_is_invalid(email):
    # Спец: '@' яг НЭГ байх ёстой
    assert validators.is_valid_email(email) is False


# ---------------------------------------------------------------
# is_valid_email: заалт 2 - '@'-ийн дараа дор хаяж нэг '.'
# ---------------------------------------------------------------
@pytest.mark.parametrize("email", ["a@b.co", "a@x.y.z", "a@mail.example.com"])
def test_email_domain_with_dot_is_valid(email):
    assert validators.is_valid_email(email) is True


@pytest.mark.parametrize("email", ["a@b", "user@localhost", "a@com"])
def test_email_domain_without_dot_is_invalid(email):
    assert validators.is_valid_email(email) is False


def test_email_dot_only_before_at_sign_is_invalid():
    # '.' нь '@'-ийн ӨМНӨ байгаа нь тооцогдохгүй
    assert validators.is_valid_email("a.b@c") is False


def test_email_dot_immediately_after_at_sign():
    # ТОДРУУЛАХ: '@'-ийн шууд дараа '.' (a@.com). Спецификацийн шууд үгээр
    # "дараах хэсэгт '.' байна" тул True гэж үзэв; гэхдээ бодит домэйн биш тул
    # багш/захиалагчаас тодруулах хэрэгтэй.
    assert validators.is_valid_email("a@.com") is True


def test_email_domain_ending_with_dot():
    # ТОДРУУЛАХ: 'a@b.' - '.' байгаа ч домэйн дутуу. Спецификацийн үгээр True.
    assert validators.is_valid_email("a@b.") is True


# ---------------------------------------------------------------
# is_valid_email: заалт 3 - '@'-ийн өмнөх хэсэг хоосон биш
# ---------------------------------------------------------------
@pytest.mark.parametrize("email", ["a@b.co", "x@y.zz", "long.name+tag@b.co"])
def test_email_non_empty_local_part_is_valid(email):
    assert validators.is_valid_email(email) is True


@pytest.mark.parametrize("email", ["@b.co", "@mail.example.com"])
def test_email_empty_local_part_is_invalid(email):
    assert validators.is_valid_email(email) is False


def test_email_empty_string_is_invalid():
    assert validators.is_valid_email("") is False


def test_email_only_at_sign_is_invalid():
    assert validators.is_valid_email("@") is False


# ---------------------------------------------------------------
# is_valid_email: заалт 4 - test.com домэйныг хүлээж авахгүй
# ---------------------------------------------------------------
@pytest.mark.parametrize("email", ["a@test.com", "john.doe@test.com"])
def test_email_test_com_domain_is_rejected(email):
    assert validators.is_valid_email(email) is False


@pytest.mark.parametrize("email", ["a@mytest.com", "a@test.co", "a@test.com.mn", "a@example.com"])
def test_email_similar_but_different_domain_is_accepted(email):
    assert validators.is_valid_email(email) is True


def test_email_test_com_uppercase():
    # ТОДРУУЛАХ: том үсэг (A@TEST.COM). Домэйн нь том/жижиг үсэг ялгахгүй тул
    # хүлээж авахгүй (False) гэж үзэв; спецификацид тодорхой заагаагүй.
    assert validators.is_valid_email("A@TEST.COM") is False


def test_email_subdomain_of_test_com():
    # ТОДРУУЛАХ: a@sub.test.com - "test.com домэйн" дэд домэйныг хамруулах эсэх
    # тодорхойгүй. Яг "test.com" биш тул хүлээж авна (True) гэж үзэв.
    assert validators.is_valid_email("a@sub.test.com") is True


# ---------------------------------------------------------------
# password_strength: 'weak' - урт < 8
# ---------------------------------------------------------------
@pytest.mark.parametrize("pw", ["abc1234", "Ab1", "1234567", "abcdefg", "a1"])
def test_password_shorter_than_8_is_weak(pw):
    assert validators.password_strength(pw) == "weak"


def test_password_empty_is_weak():
    # ТОДРУУЛАХ: хоосон мөр. Урт 0 < 8 тул weak гэж үзэв.
    assert validators.password_strength("") == "weak"


def test_password_length_7_boundary_with_digit_and_letter_is_weak():
    # Зааг: урт 7 нь тоо+үсэгтэй байсан ч weak
    assert len("abcdef1") == 7
    assert validators.password_strength("abcdef1") == "weak"


# ---------------------------------------------------------------
# password_strength: 'medium' - урт >= 8, тоо ЭСВЭЛ үсэг дутуу
# ---------------------------------------------------------------
@pytest.mark.parametrize("pw", ["abcdefgh", "ABCDEFGH", "12345678", "1234567890"])
def test_password_8plus_missing_digit_or_letter_is_medium(pw):
    assert validators.password_strength(pw) == "medium"


def test_password_length_8_letters_only_boundary_is_medium():
    assert len("abcdefgh") == 8
    assert validators.password_strength("abcdefgh") == "medium"


def test_password_length_8_digits_only_boundary_is_medium():
    assert len("12345678") == 8
    assert validators.password_strength("12345678") == "medium"


def test_password_only_symbols_8plus():
    # ТОДРУУЛАХ: зөвхөн тэмдэгт (!!!!!!!!) - тоо ч үсэг ч байхгүй. Спец: "тоо ЭСВЭЛ
    # үсэг дутуу" => medium гэж үзэв; weak/medium аль нь болох тодорхойгүй.
    assert validators.password_strength("!!!!!!!!") == "medium"


# ---------------------------------------------------------------
# password_strength: 'strong' - урт >= 8, тоо БА үсэгтэй
# ---------------------------------------------------------------
@pytest.mark.parametrize("pw", ["abcd1234", "Passw0rd", "a1234567", "1234567a", "Abcdefg1!"])
def test_password_8plus_with_digit_and_letter_is_strong(pw):
    assert validators.password_strength(pw) == "strong"


def test_password_length_8_boundary_with_digit_and_letter_is_strong():
    assert len("abcd1234") == 8
    assert validators.password_strength("abcd1234") == "strong"


def test_password_strong_with_symbols_and_spaces():
    assert validators.password_strength("pass word 1") == "strong"


def test_password_unicode_letters():
    # ТОДРУУЛАХ: кирилл/Unicode үсэг "үсэг" гэж тооцогдох эсэх спецификацид
    # заагаагүй. Үсэг гэж тооцож strong гэж үзэв.
    assert validators.password_strength("нууцүг12") == "strong"
