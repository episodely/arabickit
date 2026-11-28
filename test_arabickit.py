from arabickit import *
def test_tashkeel(): assert strip_tashkeel("بِسْمِ اللَّهِ") == "بسم الله"
def test_tatweel(): assert strip_tatweel("مــرحبا") == "مرحبا"
def test_alef(): assert normalize_letters("أحمد إبراهيم آمن") == "احمد ابراهيم امن"
def test_yaa(): assert normalize_letters("على") == "علي"
def test_digits(): assert digits_to_ascii("٢٠٢٦ و ۱۲") == "2026 و 12"
def test_digits_back(): assert digits_to_arabic("2026") == "٢٠٢٦"
def test_ta(): assert normalize_ta_marbuta("مدرسة") == "مدرسه"
def test_punct(): assert normalize_punct("كيف،؟") == "كيف,?"
def test_clean():
    assert clean("  أَهْلاً   بِكَ  ١٢  ") == "اهلا بك 12"
def test_keep_ta(): assert "ة" in clean("مدرسة")

import pytest
from arabickit import clean, strip_tashkeel, digits_to_ascii, digits_to_arabic, main

def test_empty_and_whitespace():
    assert clean("") == ""
    assert clean("   \t ") == ""

def test_tashkeel_only_and_mixed():
    assert strip_tashkeel("\u064e\u064f\u0650") == ""
    assert strip_tashkeel("مُحَمَّد abc") == "محمد abc"

def test_idempotent():
    s = "أَهْلًا بِكُمْ ١٢٣ ـــ"
    assert clean(clean(s)) == clean(s)

def test_no_mutation_of_latin_and_emoji():
    assert clean("hello 123 \u2603") == "hello 123 \u2603"

def test_persian_and_arabic_digits():
    assert digits_to_ascii("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹") == "01234567890123456789"
    assert digits_to_arabic("2026") == "٢٠٢٦"

def test_odd_spaces():
    assert clean("a\u00a0\u00a0b\u200bc") == "a b c"

def test_huge_input():
    s = ("كَلِمَة " * 200000)
    assert len(clean(s)) < len(s)

def test_regex_like_and_quotes():
    assert clean("(.*)['\"]\\") == "(.*)['\"]\\"

def test_cli_missing_file(capsys):
    assert main(["/no/such/file.txt"]) == 1
    assert "error" in capsys.readouterr().err

def test_cli_bad_encoding(tmp_path, capsys):
    p = tmp_path / "x.txt"; p.write_bytes(b"\xff\xfe\xfa bad")
    assert main([str(p)]) == 1
