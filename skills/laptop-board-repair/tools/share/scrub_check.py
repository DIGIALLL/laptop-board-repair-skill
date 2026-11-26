"""Check files before sharing a case: flags data that must not be published.
python -I scrub_check.py FILE [FILE ...]
Exit code 0 = clean, 1 = something to review (printed as file:line: reason: text).
It only reports; fix or justify every hit before publishing.
"""
import re, sys, pathlib

CHECKS = [
    # label followed by a token that contains at least one digit
    ("serial number", re.compile(r"\b(?:S/N|SN|Serial(?: ?No\.?| number)?|MO)\s*[:#=]?\s*(?=[A-Z0-9]*\d)[A-Z0-9]{6,}\b", re.I)),
    ("Lenovo-style serial", re.compile(r"\b(?:CB|PF|PC|R9|MP)(?=[0-9A-Z]*\d)[0-9A-Z]{6,8}\b")),
    ("MAC address", re.compile(r"\b[0-9A-F]{2}([:-])[0-9A-F]{2}(?:\1[0-9A-F]{2}){4}\b|\bMAC\b\s*[:=]?\s*[0-9A-F]{12}\b", re.I)),
    ("Windows product key", re.compile(r"\b[A-Z0-9]{5}(?:-[A-Z0-9]{5}){4}\b")),
    ("e-mail", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")),
    ("private IP address", re.compile(r"\b(?:10|127|192\.168|172\.(?:1[6-9]|2\d|3[01]))(?:\.\d{1,3}){2,3}\b")),
    ("local user path", re.compile(r"[A-Z]:\\Users\\[^\\\s]+|/home/[^/\s]+|/Users/[^/\s]+", re.I)),
    ("absolute local path", re.compile(r"\b[A-Z]:[\\/]", re.I)),
    # 3-3-3(4) digit groups, optional +country code; dates like 2026-11-26 do not match
    ("phone number", re.compile(r"(?<![\w.])(?:\+\d{1,3}[ -]?)?\d{3}[ -]\d{3}[ -]\d{3,4}(?![\w.])")),
    ("UUID / GUID", re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I)),
]
BINARY_EXT = {".bin", ".rom", ".cap", ".fd", ".cad", ".bdv", ".brd", ".fz", ".tvw", ".bvr", ".pdf", ".zip", ".rar", ".7z"}


def main(names):
    hits = 0
    for name in names:
        p = pathlib.Path(name)
        if p.suffix.lower() in BINARY_EXT:
            print(f"{p}: forbidden file type {p.suffix} (boardview/schematic/dump/archive)"); hits += 1; continue
        try:
            lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError as e:
            print(f"{p}: cannot read: {e}"); hits += 1; continue
        for i, line in enumerate(lines, 1):
            for reason, rx in CHECKS:
                m = rx.search(line)
                if m:
                    print(f"{p}:{i}: {reason}: {m.group(0)}"); hits += 1
    return hits


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(1 if main(sys.argv[1:]) else 0)
