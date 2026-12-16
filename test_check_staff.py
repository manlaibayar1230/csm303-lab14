"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
from check_staff import (check_uniqueness, check_completeness, check_validity,
                         check_consistency, check_accuracy, check_timeliness,
                         k_anonymity)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []


def codes(found):
    return [(n, why.split()[0]) for n, why in found]


# ------------------------------------------------------------------ Uniqueness U2
def test_u2_same_id_different_person_flags_lower_row():
    rows = rows_of(row(), row(lastname="Дорж", firstname="Сүх", email="sukh.d@example.edu"))
    assert codes(check_uniqueness(rows)) == [(3, "U2")]


def test_u2_exact_copy_is_u1_not_u2():
    # Яг ижил хуулбар нь U1; нэг мөрийг U2-д давхар тоолохгүй
    assert codes(check_uniqueness(rows_of(row(), row()))) == [(3, "U1")]


def test_u2_spacing_or_lookalike_variant_is_same_person():
    # 'Болд ' / латин 'o'-тэй нэр нь Consistency асуудал, өөр хүн биш
    rows = rows_of(row(), row(firstname="Бoлд ", ext_phone="9999"))
    assert check_uniqueness(rows) == []


# ------------------------------------------------------------------ Completeness
def test_c1_empty_required_field_is_found():
    assert codes(check_completeness(rows_of(row(email="")))) == [(2, "C1")]


def test_c1_placeholders_and_misspelled_variant_are_found():
    rows = rows_of(row(education="-"), row(job_title="0"),
                   row(unit_name="мэдээлэл байхгvй"), row(lastname="   "))   # латин v
    assert [n for n, _ in check_completeness(rows)] == [2, 3, 4, 5]


def test_c2_placeholder_in_optional_field_is_found():
    rows = rows_of(row(room="мэдээлэл байхгүй"), row(ext_phone="0"), row(room=" "))
    assert codes(check_completeness(rows)) == [(2, "C2"), (3, "C2"), (4, "C2")]


def test_c_clean_row_and_truly_empty_optional_field_not_flagged():
    assert check_completeness(rows_of(row(), row(ext_phone="", room=""))) == []


def test_c_zero_inside_value_is_not_placeholder():
    assert check_completeness(rows_of(row(room="304", ext_phone="0123"))) == []


# ------------------------------------------------------------------ Validity
def test_v_multiple_emails_in_one_cell():
    rows = rows_of(row(email="a.b@example.edu; info@example.edu"),
                   row(email="a.b@example.edu, x@example.edu"),
                   row(email="a.b@example.edu x@example.edu"))
    assert [c for _, c in codes(check_validity(rows))] == ["V2", "V2", "V2"]


def test_v_bad_email_formats():
    bad = ["a@example", "a@@example.edu", "aexample.edu", "a@example.edu."]
    rows = rows_of(*[row(email=e) for e in bad])
    assert [c for _, c in codes(check_validity(rows))] == ["V3"] * 4


def test_v_bad_dates_and_future_hire_date():
    rows = rows_of(row(hire_date="2019/03/15"), row(hire_date="15.03.2019"),
                   row(hire_date="2026-13-01"), row(hire_date="2026-09-02"))
    assert codes(check_validity(rows)) == [(2, "V6"), (3, "V6"), (4, "V6"), (5, "V7")]


def test_v_hire_date_equal_to_as_of_is_valid():
    assert check_validity(rows_of(row(hire_date="2026-09-01"))) == []


def test_v_phone_room_formats():
    rows = rows_of(row(ext_phone="123"), row(ext_phone="12345"), row(room="30"), row(room="321a"))  # латин a
    assert [c for _, c in codes(check_validity(rows))] == ["V4", "V4", "V5", "V5"]


def test_v_clean_values_not_flagged():
    rows = rows_of(row(), row(room="321а", ext_phone="0123"), row(email="a.b-c@sub.example.edu"))
    assert check_validity(rows) == []


def test_v_placeholder_is_not_double_counted():
    # '0', 'мэдээлэл байхгүй', хоосон и-мэйл нь Completeness; Validity-д тоологдохгүй
    rows = rows_of(row(ext_phone="0", room="мэдээлэл байхгүй", email=""))
    assert check_validity(rows) == []


# ------------------------------------------------------------------ Consistency
def test_k_latin_lookalike_in_name():
    rows = rows_of(row(firstname="Tэмүүлэн"), row(lastname="Эpдэнэ"))
    assert [c for _, c in codes(check_consistency(rows))] == ["K2", "K2"]


def test_k_extra_spaces_in_name():
    rows = rows_of(row(lastname=" Сүх"), row(firstname="Бат "), row(firstname="Нямдорж  "))
    assert [c for _, c in codes(check_consistency(rows))] == ["K1", "K1", "K1"]


def test_k_education_spellings_outside_list():
    rows = rows_of(*[row(education=v) for v in ["MSc", "магистр", "Магистр ", "Бакалавр.", "Доктор (Ph.D)"]])
    assert [c for _, c in codes(check_consistency(rows))] == ["K4"] * 5


def test_k_job_title_outside_list():
    assert codes(check_consistency(rows_of(row(job_title="Лаборант")))) == [(2, "K3")]


def test_k_clean_names_titles_and_hyphen_not_flagged():
    rows = rows_of(row(), row(lastname="Бат-Эрдэнэ", firstname="Өнөр", job_title="Дэд профессор",
                              education="Доктор"))
    assert check_consistency(rows) == []


# ------------------------------------------------------------------ Accuracy
def test_a2_unit_name_mismatch():
    rows = rows_of(row(unit_name="Программ хангамжийн тэнхим"))
    assert codes(check_accuracy(rows, UNITS)) == [(2, "A2")]


def test_a1_unknown_unit_id():
    assert codes(check_accuracy(rows_of(row(unit_id="U99")), UNITS)) == [(2, "A1")]


def test_a_matching_reference_not_flagged():
    rows = rows_of(row(), row(unit_id="U02", unit_name="Программ хангамжийн тэнхим"))
    assert check_accuracy(rows, UNITS) == []


# ------------------------------------------------------------------ Timeliness
def test_t1_day_before_boundary_is_stale():
    assert codes(check_timeliness(rows_of(row(updated_at="2024-08-31")))) == [(2, "T1")]


def test_t1_boundary_date_is_not_stale():
    # Толь: «< 2024-09-01» — 2024-09-01 өөрөө хуучираагүй
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"), row())) == []


def test_t1_invalid_date_is_left_to_validity():
    assert check_timeliness(rows_of(row(updated_at="2019/01/01"))) == []


# ------------------------------------------------------------------ k-anonymity
def test_k_anonymity_unique_combination():
    rows = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003", education="Доктор"))
    assert k_anonymity(rows) == [4]


def test_k_anonymity_all_shared_is_empty():
    assert k_anonymity(rows_of(row(), row(staff_id="S10002"))) == []
