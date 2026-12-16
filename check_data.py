#!/usr/bin/env python3
"""
Лаб 14, Ажил 4: synthetic хэрэглэгчийн CSV-ийн чанарын шалгалт.

Ажиллуулах:  python3 check_data.py users.csv
Шалгалтууд:
  - толгой мөр  name,email,age,country,role
  - мөрийн тоо  (хүлээгдэх 20 өгөгдлийн мөр)
  - хоосон талбар (зөвхөн зайтай утга ч хоосонд тооцогдоно)
  - и-мэйлийн формат  локал@домэйн.tld, нэг нүдэнд нэг хаяг
  - и-мэйлийн давхардал (том/жижиг үсэг ялгахгүй)
  - насны муж  0 < age < 120, бүхэл тоо
Мөрийн дугаар: толгой = 1, эхний өгөгдлийн мөр = 2 (Ажил 5-тай ижил).
Гарах код: асуудал олдвол 1, цэвэр бол 0.
"""
import csv
import re
import sys

HEADER = ["name", "email", "age", "country", "role"]
EXPECTED_ROWS = 20
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$")


def check(path):
    problems = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header != HEADER:
            problems.append(f"Мөр 1: толгой буруу — {header} (хүлээгдэх {HEADER})")
        rows = [(n, r) for n, r in enumerate(reader, start=2) if r]  # бүрэн хоосон мөрийг алгасна

    if len(rows) != EXPECTED_ROWS:
        problems.append(f"Мөрийн тоо: {len(rows)} (хүлээгдэх {EXPECTED_ROWS})")

    emails = {}  # жижиг үсэгт шилжүүлсэн и-мэйл -> [мөрүүд]
    for n, r in rows:
        if len(r) != len(HEADER):
            problems.append(f"Мөр {n}: багана {len(r)} (хүлээгдэх {len(HEADER)})")
            r = (r + [""] * len(HEADER))[: len(HEADER)]
        rec = dict(zip(HEADER, r))

        for field in HEADER:
            if rec[field].strip() == "":
                problems.append(f"Мөр {n}: {field} хоосон")

        email = rec["email"].strip()
        if email:
            if not EMAIL_RE.match(email):
                problems.append(f"Мөр {n}: email={rec['email']!r} — формат буруу")
            emails.setdefault(email.lower(), []).append(n)

        age = rec["age"].strip()
        if age:
            try:
                a = int(age)
            except ValueError:
                problems.append(f"Мөр {n}: age={age!r} — бүхэл тоо биш")
            else:
                if not 0 < a < 120:
                    problems.append(f"Мөр {n}: age={a} — мужаас гадуур (0<age<120)")

    for email, lines in emails.items():
        if len(lines) > 1:
            problems.append(f"Мөр {', '.join(map(str, lines))}: {email} давхардсан")

    print(f"Файл: {path}")
    print(f"Өгөгдлийн мөр: {len(rows)}")
    for p in problems:
        print("  " + p)
    print(f"Нийт асуудал: {len(problems)}" if problems else "Асуудал олдсонгүй — цэвэр.")
    return problems


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Хэрэглээ: python3 check_data.py users.csv")
    sys.exit(1 if check(sys.argv[1]) else 0)
