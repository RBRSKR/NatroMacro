"""AutoHotkey v2 문자열 리터럴 토크나이저 / 번역 적용 도구.

사용법:
  python -I ahk_strings.py extract <file.ahk> <out.json>
      파일 안의 모든 문자열 리터럴을 id, 줄 번호, 같은 줄의 코드 문맥과 함께 JSON으로 저장.
  python -I ahk_strings.py apply <file.ahk> <translations.json>
      {"id": {"src": 원문, "ko": 번역문}} 형식의 번역표를 적용. 원문이 일치하지 않으면 중단.
  python -I ahk_strings.py check <original.ahk> <translated.ahk>
      문자열 리터럴을 모두 지운 뒤 두 파일이 같은지 확인
      (= 변수명, 함수명, 로직이 하나도 바뀌지 않았음을 보증).

파일은 UTF-8(BOM 유지) + 원래 줄바꿈 그대로 읽고 씁니다.
"""
import json
import re
import sys

SECTION_OPEN = re.compile(r"^\((?:\s+|Join\S*|LTrim\d*|RTrim0|Comments?|Com|C|%|`)*$", re.I)


def read(path):
    with open(path, "rb") as f:
        raw = f.read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw[3:].decode("utf-8") if bom else raw.decode("utf-8")
    return text, bom


def write(path, text, bom):
    with open(path, "wb") as f:
        f.write((b"\xef\xbb\xbf" if bom else b"") + text.encode("utf-8"))


def tokenize(src):
    """문자열 리터럴의 (시작, 끝) 위치 목록. 시작은 여는 따옴표, 끝은 닫는 따옴표 다음 위치.
    이어쓰기 섹션 '(' ... ')' 안에서는 따옴표 문자열이 여러 줄에 걸칠 수 있음."""
    out = []
    i, n = 0, len(src)
    line_start = True
    prev = "\n"
    section = False

    def at_line(pos):
        nonlocal section
        le = src.find("\n", pos)
        ln = src[pos: n if le < 0 else le].strip()
        if not section and SECTION_OPEN.match(ln):
            section = True
        elif section and ln.startswith(")"):
            section = False

    at_line(0)
    while i < n:
        c = src[i]
        if c == "\n":
            line_start = True
            prev = c
            i += 1
            at_line(i)
            continue
        if c in " \t\r":
            prev = c
            i += 1
            continue
        if line_start and src.startswith("/*", i):
            j = src.find("*/", i + 2)
            i = n if j < 0 else j + 2
            line_start = False
            continue
        if c == ";" and (line_start or prev in " \t") and not section:
            j = src.find("\n", i)
            i = n if j < 0 else j
            continue
        line_start = False
        if c in "\"'":
            q = c
            j = i + 1
            raw = False  # 따옴표 뒤에 열린 섹션 안에서는 따옴표 문자가 그대로 글자로 취급됨
            while j < n:
                d = src[j]
                if d == "`":
                    j += 2
                    continue
                if d == q and not raw:
                    break
                if d == "\n":
                    was = section
                    at_line(j + 1)  # ')' 줄이면 섹션이 닫히지만 문자열은 그 줄의 따옴표까지 이어짐
                    if not was and section:
                        raw = True
                    elif was and not section:
                        raw = False
                    if not (was or section):
                        raise ValueError(f"줄을 넘는 따옴표 (줄 {src.count(chr(10), 0, i) + 1})")
                j += 1
            if j >= n:
                raise ValueError(f"닫히지 않은 문자열 (줄 {src.count(chr(10), 0, i) + 1})")
            out.append((i, j + 1))
            prev = q
            i = j + 1
            continue
        prev = c
        i += 1
    return out


def line_of(src, pos):
    return src.count("\n", 0, pos) + 1


def cmd_extract(path, out):
    src, _ = read(path)
    items = []
    for idx, (s, e) in enumerate(tokenize(src)):
        ls = src.rfind("\n", 0, s) + 1
        le = src.find("\n", e)
        le = len(src) if le < 0 else le
        items.append({
            "id": idx,
            "line": line_of(src, s),
            "src": src[s:e],
            "ctx": (src[ls:s] + "⟦…⟧" + src[e:le]).strip()[:200],
        })
    with open(out, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=1)
    print(f"{len(items)} literals -> {out}")


def cmd_apply(path, tpath):
    src, bom = read(path)
    with open(tpath, encoding="utf-8") as f:
        table = json.load(f)
    toks = tokenize(src)
    reps = []
    for k, v in table.items():
        s, e = toks[int(k)]
        if src[s:e] != v["src"]:
            raise SystemExit(f"id {k} 원문 불일치: {src[s:e]!r} != {v['src']!r}")
        ko = v["ko"]
        if ko[0] != v["src"][0] or ko[-1] != v["src"][-1]:
            raise SystemExit(f"id {k}: 번역문의 따옴표가 원문과 다름: {ko!r}")
        if "\r\n" in v["src"]:
            ko = ko.replace("\r\n", "\n").replace("\n", "\r\n")  # 원문 줄바꿈 형식 유지
        reps.append((s, e, ko))
    for s, e, ko in sorted(reps, reverse=True):
        src = src[:s] + ko + src[e:]
    if len(tokenize(src)) != len(toks):
        raise SystemExit("적용 후 리터럴 개수가 달라짐! 번역문 안의 따옴표 이스케이프를 확인하세요.")
    write(path, src, bom)
    print(f"{len(reps)} translations applied -> {path}")


def strip(src):
    out, last = [], 0
    for s, e in tokenize(src):
        out.append(src[last:s])
        out.append('""')
        last = e
    out.append(src[last:])
    return "".join(out)


def cmd_check(a, b):
    sa, _ = read(a)
    sb, _ = read(b)
    xa, xb = strip(sa), strip(sb)
    if xa == xb:
        print(f"OK   {b}")
        return 0
    la, lb = xa.split("\n"), xb.split("\n")
    for i, (x, y) in enumerate(zip(la, lb)):
        if x != y:
            print(f"FAIL {b} (리터럴 제외 {i + 1}번째 줄)\n  원본: {x.strip()}\n  번역: {y.strip()}")
            break
    else:
        print(f"FAIL {b}: 줄 수 다름 {len(la)} vs {len(lb)}")
    return 1


if __name__ == "__main__":
    cmd, *args = sys.argv[1:]
    sys.exit({"extract": cmd_extract, "apply": cmd_apply, "check": cmd_check}[cmd](*args) or 0)
