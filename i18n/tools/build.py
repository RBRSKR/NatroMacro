"""번역 TSV -> apply 용 JSON 변환.

python -I build.py <extract.json> <ko.tsv> <out.json>

ko.tsv 한 줄 = id<TAB>번역문 (따옴표 제외, AHK 이스케이프 그대로: `n, `" 등)
여러 줄 이어쓰기 문자열은 줄바꿈을 ⏎ 로 적습니다.
'#' 로 시작하는 줄과 빈 줄은 무시합니다.
"""
import json
import sys


def main(extract, tsv, out):
    data = {str(x["id"]): x for x in json.load(open(extract, encoding="utf-8"))}
    table = {}
    for n, line in enumerate(open(tsv, encoding="utf-8"), 1):
        line = line.rstrip("\n")
        if not line.strip() or line.startswith("#"):
            continue
        k, ko = line.split("\t", 1)
        src = data[k]["src"]
        q = src[0]
        body = ko.replace("⏎", "\n")
        # 이스케이프되지 않은 같은 종류의 따옴표 검사 (이어쓰기 섹션 안은 예외)
        if "\n" not in src:
            i = 0
            while i < len(body):
                if body[i] == "`":
                    i += 2
                    continue
                if body[i] == q:
                    raise SystemExit(f"{tsv}:{n} id {k}: 이스케이프 안 된 {q} 가 있음")
                i += 1
        table[k] = {"src": src, "ko": q + body + q}
    json.dump(table, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(table), "entries ->", out)


if __name__ == "__main__":
    main(*sys.argv[1:])
