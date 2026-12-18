#!/usr/bin/env python
"""보고서의 수치가 results/<이름>/ 의 파일에 있는 값인지 확인한다(근거 없는 수치 검출). 표준 라이브러리만 사용한다.

- 소수(예: 0.8881, 56.46)는 소수 자릿수에 맞춰 반올림한 값이 results 의 어느 수치와 같아야 한다.
- 두 자리 이상 정수(예: 142, 577)는 results 에 같은 정수가 있어야 한다. 연도(19xx, 20xx)와 URL 안의 숫자는 건너뛴다.
- 찾지 못한 수치는 줄 번호와 함께 출력하고 종료 코드 1 로 끝낸다. 이 경우 보고서가 아니라 results 에서 값을 다시 가져온다.

사용: python check_numbers.py --report report/report.md --dir results/propranolol
"""
import argparse
import re
import sys
from pathlib import Path

DECIMAL = re.compile(r"(?<![A-Za-z0-9_.])([-−–]?\d+\.\d+)(?![A-Za-z0-9_.])")
INTEGER = re.compile(r"(?<![A-Za-z0-9_.-])(\d{1,3}(?:,\d{3})+|\d{2,})(?![A-Za-z0-9_])")
VERSION = re.compile(r"\d+\.\d+\.\d+")
URL = re.compile(r"https?://\S+")
SCIENTIFIC = re.compile(
    r"(?<![A-Za-z0-9_.])([+-]?\d+(?:\.\d+)?)\s*[×x]\s*10\s*([⁻−-]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+|[+-]?\d+)(?![A-Za-z0-9_])"
)
SUPERSCRIPT_DIGITS = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")
SOURCE_DECIMAL = re.compile(r"(?<![A-Za-z0-9_.])[-+]?\d+\.\d+(?:[eE][-+]?\d+)?(?![A-Za-z0-9_.])")
# Unit conversion used by the report: degrees Celsius = kelvin - 273.15.
KNOWN_CONSTANTS = {273.15}


def clean(line):
    line = URL.sub(" ", line)
    line = VERSION.sub(" ", line)
    return re.sub(r"\([^)\s]*\.(?:png|jpe?g|svg|gif)\)(\{width=[\d.]+\})?", " ", line)


def source_numbers(root):
    decimals, integers = list(KNOWN_CONSTANTS), set()
    for path in Path(root).rglob("*"):
        if path.suffix.lower() not in {".json", ".csv", ".md", ".txt"} or not path.is_file():
            continue
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        decimals += [float(x) for x in SOURCE_DECIMAL.findall(text)]
        integers |= set(re.findall(r"(?<![\w.])\d+(?![\w.])", text))
    return decimals, integers


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--report", required=True, type=Path)
    ap.add_argument("--dir", required=True, type=Path)
    ap.add_argument("--no-integers", action="store_true", help="정수는 확인하지 않는다")
    args = ap.parse_args()

    decimals, integers = source_numbers(args.dir)
    rounded = {}
    bad, checked = [], 0
    for no, raw in enumerate(args.report.read_text(encoding="utf-8").splitlines(), 1):
        if raw.lstrip().startswith("#"):
            continue
        line = clean(raw)
        scientific = list(SCIENTIFIC.finditer(line))
        for m in scientific:
            mantissa = float(m.group(1))
            exponent_text = m.group(2).translate(SUPERSCRIPT_DIGITS).replace("⁻", "-").replace("−", "-")
            exponent = int(exponent_text)
            value = mantissa * (10 ** exponent)
            significant_digits = len(m.group(1).lstrip("+-").replace(".", "").lstrip("0"))
            tolerance = 0.5 * (10 ** (exponent - significant_digits + 1))
            checked += 1
            if not any(abs(source - value) <= tolerance for source in decimals):
                bad.append((no, m.group(0), raw.strip()))
        for m in reversed(scientific):
            line = line[:m.start()] + " " * (m.end() - m.start()) + line[m.end():]
        for m in DECIMAL.finditer(line):
            token = m.group(1).replace("−", "-").replace("–", "-")
            places = len(token.split(".")[1])
            table = rounded.setdefault(places, {round(v, places) for v in decimals})
            checked += 1
            if round(float(token), places) not in table:
                bad.append((no, m.group(0), raw.strip()))
        if not args.no_integers:
            for m in INTEGER.finditer(DECIMAL.sub(" ", line)):
                token = m.group(1).replace(",", "")
                if re.fullmatch(r"(19|20)\d\d", token):
                    continue
                checked += 1
                approximate = raw[max(0, m.start() - 6):m.start()].rstrip().endswith("약")
                rounded_evidence = (
                    token.isdigit()
                    and int(token) % 100 == 0
                    and any(value.isdigit() and int(round(int(value) / 100) * 100) == int(token) for value in integers)
                )
                if token not in integers and not (approximate and rounded_evidence):
                    bad.append((no, m.group(0), raw.strip()))
    print("확인한 수치 %d개, 근거를 찾지 못한 수치 %d개" % (checked, len(bad)))
    for no, token, text in bad:
        print("  %d줄  %s  ← %s" % (no, token, text[:90]))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
