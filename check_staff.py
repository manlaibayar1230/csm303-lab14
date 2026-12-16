#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Туслах
# Толины «Заавал» багана
REQUIRED = ["staff_id", "lastname", "firstname", "unit_id", "unit_name",
            "job_title", "education", "email", "hire_date", "updated_at"]
OPTIONAL = ["ext_phone", "room"]
JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
              "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
              "Инженер", "Менежер"}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
STALE_BEFORE = date(2024, 9, 1)       # толь: < 2024-09-01 бол хуучирсан

# Кириллтэй ижил харагддаг латин үсэг -> кирилл (зөвхөн харьцуулалт/таних зорилгоор)
LOOKALIKE = str.maketrans("aceopxyABCEHKMOPTXv", "асеорхуАВСЕНКМОРТХү")

STAFF_ID_RE = re.compile(r"S\d{5}")
NAME_RE = re.compile(r"[А-Яа-яЁёӨөҮү]+(?:-[А-Яа-яЁёӨөҮү]+)*")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"\d{4}")
ROOM_RE = re.compile(r"\d{3}[а-яёөү]?")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")


def is_placeholder(value):
    """Толины «Дутуу утга»: хоосон, зөвхөн зай, '-', '0', 'мэдээлэл байхгүй'
    (латин 'v' гэх мэт буруу үсэгтэй бичлэгийг ч оруулна)."""
    v = " ".join(value.split()).lower().translate(LOOKALIKE)
    return v in ("", "-", "0", "мэдээлэл байхгүй")


def parse_date(value):
    """YYYY-MM-DD бол date, эс бол None (2026-13-01 г.м. байхгүй огноо ч None)."""
    if not DATE_RE.fullmatch(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def person_key(r):
    """U2-д: нэг хүн мөн эсэхийг овог+нэрээр. Зай/латин үсгийн ялгааг (Consistency
    зөрчил) өөр хүн гэж үзэхгүйн тулд хэвийн болгоно."""
    return tuple(" ".join(r[k].split()).translate(LOOKALIKE) for k in ("lastname", "firstname"))


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    found = []
    seen = set()
    owner = {}                       # staff_id -> анх гарсан хүний person_key
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
            continue                 # хуулбар мөр U2-д давхар тоологдохгүй
        seen.add(key)
        sid = r["staff_id"]
        if sid in owner and owner[sid] != person_key(r):
            found.append((n, f"U2 {sid} өөр хүнд давхар олгогдсон"))
        owner.setdefault(sid, person_key(r))
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    found = []
    for n, r in rows:
        for f in REQUIRED:
            if is_placeholder(r[f]):
                found.append((n, f"C1 заавал талбар {f} утгагүй ({r[f]!r})"))
        for f in OPTIONAL:
            # Заавал биш талбарт жинхэнэ хоосон нүд зөвшөөрөгдөнө; орлуулагч утга бол зөрчил
            if r[f] != "" and is_placeholder(r[f]):
                found.append((n, f"C2 {f} орлуулагч утга ({r[f]!r})"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Формат/муж. Утга байгаа (орлуулагч биш) үед л шалгана."""
    found = []
    for n, r in rows:
        def present(f):
            return not is_placeholder(r[f])

        if present("staff_id") and not STAFF_ID_RE.fullmatch(r["staff_id"]):
            found.append((n, f"V1 staff_id формат буруу ({r['staff_id']!r})"))
        if present("email"):
            e = r["email"].strip()
            if e.count("@") > 1 and any(sep in e for sep in (";", ",", " ")):
                found.append((n, f"V2 нэг нүдэнд олон и-мэйл ({r['email']!r})"))
            elif not EMAIL_RE.fullmatch(r["email"]):
                found.append((n, f"V3 и-мэйл формат буруу ({r['email']!r})"))
        if r["ext_phone"] != "" and present("ext_phone") and not PHONE_RE.fullmatch(r["ext_phone"]):
            found.append((n, f"V4 ext_phone 4 орон биш ({r['ext_phone']!r})"))
        if r["room"] != "" and present("room") and not ROOM_RE.fullmatch(r["room"]):
            found.append((n, f"V5 room формат буруу ({r['room']!r})"))
        if present("hire_date"):
            d = parse_date(r["hire_date"])
            if d is None:
                found.append((n, f"V6 hire_date YYYY-MM-DD хүчинтэй огноо биш ({r['hire_date']!r})"))
            elif d > AS_OF:
                found.append((n, f"V7 hire_date as-of-оос хойш ({r['hire_date']})"))
        if present("updated_at") and parse_date(r["updated_at"]) is None:
            found.append((n, f"V8 updated_at YYYY-MM-DD хүчинтэй огноо биш ({r['updated_at']!r})"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """Нэг зүйл нэг л янзаар: нэрний үсэг, зай, хяналттай жагсаалт."""
    found = []
    for n, r in rows:
        for f in ("lastname", "firstname"):
            v = r[f]
            if is_placeholder(v):
                continue
            if v != v.strip() or "  " in v:
                found.append((n, f"K1 {f} илүү зайтай ({v!r})"))
            if not NAME_RE.fullmatch(v.strip()):
                latin = sorted({c for c in v if c.isascii() and c.isalpha()})
                why = f"латин үсэг {''.join(latin)}" if latin else "кирилл бус тэмдэгт"
                found.append((n, f"K2 {f} зөвхөн кирилл биш — {why} ({v!r})"))
        if not is_placeholder(r["job_title"]) and r["job_title"] not in JOB_TITLES:
            found.append((n, f"K3 job_title жагсаалтаас гадуур ({r['job_title']!r})"))
        if not is_placeholder(r["education"]) and r["education"] not in EDUCATION:
            found.append((n, f"K4 education яг жагсаалтын бичлэг биш ({r['education']!r})"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    found = []
    for n, r in rows:
        uid = r["unit_id"]
        if is_placeholder(uid):
            continue
        if uid not in units:
            found.append((n, f"A1 unit_id лавлахад байхгүй ({uid!r})"))
        elif not is_placeholder(r["unit_name"]) and r["unit_name"] != units[uid]:
            found.append((n, f"A2 {uid} нэр лавлахтай таарахгүй ({r['unit_name']!r} ≠ {units[uid]!r})"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    found = []
    for n, r in rows:
        d = parse_date(r["updated_at"])
        if d is not None and d < STALE_BEFORE:
            found.append((n, f"T1 updated_at хуучирсан ({r['updated_at']} < 2024-09-01)"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    combos = Counter(tuple(r[q] for q in qi) for _, r in rows)
    return [n for n, r in rows if combos[tuple(r[q] for q in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
