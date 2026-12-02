"""Arabic text cleanup: tashkeel, letter variants, digits, tatweel."""
import re, sys, argparse

TASHKEEL = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]")
TATWEEL = "\u0640"
AR_DIGITS = "٠١٢٣٤٥٦٧٨٩"
FA_DIGITS = "۰۱۲۳۴۵۶۷۸۹"

def strip_tashkeel(s): return TASHKEEL.sub("", s)
def strip_tatweel(s): return s.replace(TATWEEL, "")

def normalize_letters(s):
    """Alef variants -> ا, ى -> ي, ة kept (use normalize_ta_marbuta to change)."""
    for a in "أإآٱ":
        s = s.replace(a, "ا")
    return s.replace("ى", "ي")

def normalize_ta_marbuta(s): return s.replace("ة", "ه")

def digits_to_ascii(s):
    table = {ord(c): str(i) for i, c in enumerate(AR_DIGITS)}
    table.update({ord(c): str(i) for i, c in enumerate(FA_DIGITS)})
    return s.translate(table)

def digits_to_arabic(s):
    return s.translate({ord(str(i)): c for i, c in enumerate(AR_DIGITS)})

def normalize_punct(s):
    return s.replace("،", ",").replace("؛", ";").replace("؟", "?")

def collapse_spaces(s): return re.sub(r"[ \t\u00a0\u200b\u200c\u200f\u200e\ufeff]+", " ", s).strip()

def clean(s, ta_marbuta=False, ascii_digits=True):
    s = strip_tashkeel(strip_tatweel(s))
    s = normalize_letters(s)
    if ta_marbuta: s = normalize_ta_marbuta(s)
    if ascii_digits: s = digits_to_ascii(s)
    return collapse_spaces(s)

def _decode(data, source):
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError(f"{source} is not valid UTF-8 (byte {exc.start}); convert it to UTF-8 first")

def read_input(path):
    """Read the input as text, or raise ValueError with a message safe to print."""
    if path is None:
        stream = getattr(sys.stdin, "buffer", None)
        if stream is None:          # already a text stream (tests, some runners)
            return sys.stdin.read()
        return _decode(stream.read(), "stdin")
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except FileNotFoundError:
        raise ValueError(f"no such file: {path}")
    except IsADirectoryError:
        raise ValueError(f"is a directory: {path}")
    except PermissionError:
        raise ValueError(f"permission denied: {path}")
    except OSError as exc:
        raise ValueError(f"could not read {path}: {exc.strerror or exc}")
    return _decode(data, path)

def main(argv=None):
    ap = argparse.ArgumentParser(prog="arabickit")
    ap.add_argument("file", nargs="?")
    ap.add_argument("--ta-marbuta", action="store_true", help="also turn ة into ه")
    ap.add_argument("--keep-digits", action="store_true", help="do not convert Arabic-Indic digits")
    a = ap.parse_args(argv)
    try:
        text = read_input(a.file)
    except ValueError as exc:
        print(f"arabickit: {exc}", file=sys.stderr)
        return 1
    try:
        print("\n".join(clean(l, a.ta_marbuta, not a.keep_digits) for l in text.splitlines()))
    except BrokenPipeError:
        try:
            sys.stdout.close()
        except BrokenPipeError:
            pass
    return 0

if __name__ == "__main__":
    sys.exit(main())
