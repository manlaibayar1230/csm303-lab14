# Ажил 2 — Код → нэгжийн тест

- **AI:** Claude Sonnet 5.5 (`claude-sonnet-5-5`), Claude Code-ийн дэд агент. Хоёр туршилтыг ТУСДАА, бие биенээ мэдэхгүй сессээр хийсэн.
- **Огноо:** 2026-12-16

## 2.1 Бүтэн файл (спецификаци + код) → `tests_ai/test_validators.py`

### Prompt

````
Чи туршлагатай Python тест инженер. Доорх модулийн толгойн docstring бол СПЕЦИФИКАЦИ, функцууд бол хэрэгжүүлэлт. Энэ модульд pytest тестүүд бич.

Дүрэм:
1. Код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич (кодын одоогийн үр дүнд тааруулж болохгүй).
2. Спецификацийн заалт бүрд дор хаяж нэг эерэг, нэг сөрөг тест; зааг утгууд (урт 7/8 г.м.).
3. Спецификаци тодорхой хэлээгүй тохиолдлыг (жишээ нь том үсэг, '@'-ийн шууд дараа '.') тест болгохдоо коммент дотор "ТОДРУУЛАХ" гэж тэмдэглэ.
4. `import validators` гэж импортлох; файл нь tests_ai/test_validators.py болно. pytest.mark.parametrize ашиглаж болно. Тест бүрт ойлгомжтой нэр өг.

```python
"""
Лаб 14, Ажил 2-ын бай модуль.

СПЕЦИФИКАЦИ (бизнесийн шаардлага):
  is_valid_email(email):
    1. '@' тэмдэгт яг НЭГ байх ёстой.
    2. '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' байх ёстой (домэйн: b.co г.м).
    3. '@'-ийн өмнөх хэсэг хоосон биш байх ёстой.
    4. test.com домэйныг (дотоод тестийн домэйн тул) хүлээж авахгүй.
    Бүгд биелвэл True, эс бөгөөс False.

  password_strength(pw):
    'weak'   — урт < 8
    'medium' — урт >= 8, гэхдээ тоо ЭСВЭЛ үсэг дутуу
    'strong' — урт >= 8, дор хаяж нэг тоо БА нэг үсэгтэй

АНХААР: Хэрэгжүүлэлт спецификациас зөрсөн байж болно —
AI-гаар тест бичүүлээд аль нь буруугаа олох нь таны ажил.
"""


def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```
````

### AI-ийн хариултын гол хэсэг (тайлбар)

> **Олсон зөрүүнүүд (хэрэгжүүлэлт vs спецификаци)**
>
> **is_valid_email**: код нь зөвхөн "'@' байгаа эсэх" болон "`@test.com`-оор төгсөх эсэх"-ийг шалгадаг. Иймээс:
> 1. Заалт 1 зөрнө: '@' яг НЭГ байх ёстой ч `a@@b.co`, `a@b@c.co` True буцаана.
> 2. Заалт 2 зөрнө: '@'-ийн дараа '.' шалгадаггүй. `a@b` True буцаана (False байх ёстой).
> 3. Заалт 3 зөрнө: `@b.co` (өмнөх хэсэг хоосон) True буцаана. Мөн '@'-ийн өмнөх '.' нь тооцогдохгүй: `a.b@c` False байх ёстой.
> 4. Заалт 4 үндсэндээ зөв (`a@test.com` False). Харин том үсэг (`A@TEST.COM`) болон дэд домэйн (`a@sub.test.com`) спецификацид тодорхойгүй, ТОДРУУЛАХ.
>
> **password_strength**: спецификацтай таарч байна (7/8 зааг зөв). Тодорхойгүй зүйл: хоосон мөр, тэмдэгт л бүхий 8+ тэмдэгт, Unicode үсэг. Эдгээрийг ТОДРУУЛАХ гэж тэмдэглэв.
>
> Одоогийн кодоор унах ёстой тестүүд: '@' олон, '.' байхгүй, хоосон local part, '.' нь зөвхөн '@'-ийн өмнө байх тохиолдлууд.

Код нь AI-ийн өгснөөр, засваргүй `tests_ai/test_validators.py`-д хадгалагдсан (commit «Ажил 2a»).

## 2.2 Зөвхөн код (docstring-гүй) → `tests_ai_code_only/test_validators_code_only.py`

### Prompt

````
Чи туршлагатай Python тест инженер. Доорх `validators.py` модульд pytest тестүүд бич. `import validators` гэж импортлох; файл нь tests_ai_code_only/test_validators_code_only.py болно. Ердийн, зааг, сөрөг тохиолдлуудыг хамруул.

```python
def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```
````

### AI-ийн хариултын гол хэсэг

> Доорх файл нь `validators` модулийн ердийн, зааг болон сөрөг тохиолдлуудыг pytest-ээр хамарсан тест юм. Би тестийг ажиллуулаагүй бөгөөд зөвхөн өгөгдсөн кодын логикт үндэслэн бичсэн.

Анхаарах мөрүүд (AI кодын алдааг «зөв» гэж бичсэн):

```python
    "a@b",                                       # test_is_valid_email_valid — домэйнд цэггүй
def test_is_valid_email_only_at_sign():
    # Одоогийн код "@" агуулсан л бол хүчинтэйд тооцно
    assert validators.is_valid_email("@") is True
def test_is_valid_email_multiple_at_signs():
    assert validators.is_valid_email("a@b@c.com") is True
```
