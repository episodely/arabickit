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
    err = capsys.readouterr().err
    assert "no such file" in err and "Traceback" not in err

def test_cli_bad_encoding(tmp_path, capsys):
    p = tmp_path / "x.txt"; p.write_bytes(b"\xff\xfe\xfa bad")
    assert main([str(p)]) == 1

# --- regression tests for the 0.2.0 hardening pass ---

def test_bom_is_stripped():
    assert clean("\ufeffبِسْمِ الله") == "بسم الله"
    assert clean("a\ufeffb") == "a b"

def test_cli_bom_file(tmp_path, capsys):
    p = tmp_path / "bom.txt"
    p.write_bytes(b"\xef\xbb\xbf" + "بِسْمِ الله".encode("utf-8"))
    assert main([str(p)]) == 0
    out = capsys.readouterr().out
    assert out == "بسم الله\n" and not out.startswith("\ufeff")

def test_cli_directory_is_clean(tmp_path, capsys):
    assert main([str(tmp_path)]) == 1
    err = capsys.readouterr().err
    assert "is a directory" in err and "Traceback" not in err

def test_cli_bad_encoding_message(tmp_path, capsys):
    p = tmp_path / "x.txt"; p.write_bytes(b"\xff\xfe\xfa bad")
    assert main([str(p)]) == 1
    err = capsys.readouterr().err
    assert "UTF-8" in err and "Traceback" not in err

class _FakeStdin:
    def __init__(self, data): self.buffer = __import__("io").BytesIO(data)

def test_cli_stdin_bytes(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", _FakeStdin("أَهْلاً ١٢".encode("utf-8")))
    assert main([]) == 0
    assert capsys.readouterr().out == "اهلا 12\n"

def test_cli_stdin_bad_utf8(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", _FakeStdin(b"\xff\xfe"))
    assert main([]) == 1
    assert "UTF-8" in capsys.readouterr().err

def test_cli_stdin_text_stream(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", __import__("io").StringIO("مــرحبا"))
    assert main([]) == 0
    assert capsys.readouterr().out == "مرحبا\n"

def test_cli_keep_digits_and_ta(tmp_path, capsys):
    p = tmp_path / "t.txt"; p.write_text("مدرسة ١٢", encoding="utf-8")
    assert main([str(p), "--keep-digits", "--ta-marbuta"]) == 0
    assert capsys.readouterr().out == "مدرسه ١٢\n"
