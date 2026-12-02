"""번역 TSV -> apply 용 JSON 변환.

python -I build.py <extract.json> <ko.tsv> <out.json>

ko.tsv 형식
  한 줄 항목:  id<TAB>번역문            (따옴표 제외, AHK 이스케이프 그대로: `n, `" 등)
  여러 줄 항목(이어쓰기 섹션):
      <<< id
      (따옴표 사이의 내용을 파일에 들어갈 모양 그대로, 들여쓰기 포함)
      >>>
'#' 로 시작하는 줄과 빈 줄은 무시합니다 (여러 줄 항목 안에서는 그대로 유지).
"""
import json
import sys


def check_quotes(body, q, where):
    i = 0
    while i < len(body):
        if body[i] == "`":
            i += 2
            continue
        if body[i] == q:
            raise SystemExit(f"{where}: 이스케이프 안 된 {q} 가 있음")
        i += 1


def main(extract, tsv, out):
    data = {str(x["id"]): x for x in json.load(open(extract, encoding="utf-8"))}
    table = {}
    lines = open(tsv, encoding="utf-8").read().replace("\r\n", "\n").split("\n")
    n = 0
    while n < len(lines):
        line = lines[n]
        n += 1
        if line.startswith("<<< "):
            k = line[4:].strip()
            body = []
            while lines[n] != ">>>":
                body.append(lines[n])
                n += 1
            n += 1
            src = data[k]["src"]
            body = "\n".join(body)
            if "\n" not in src:
                raise SystemExit(f"{tsv}:{n} id {k}: 원문은 한 줄인데 여러 줄 번역")
            table[k] = {"src": src, "ko": src[0] + body + src[-1]}
            continue
        if line.startswith("~~~ "):
            # 부분 교체: 큰 리터럴(생성 스크립트 코드 등) 안의 한 조각만 바꾼다
            #   ~~~ id
            #   원문 조각 (한 줄)
            #   번역 조각 (한 줄)
            #   ("~~~ id *" 이면 같은 조각이 여러 번 나와도 모두 바꾼다)
            k = line[4:].strip()
            every = k.endswith("*")
            k = k.rstrip("* ").strip()
            old, new = lines[n], lines[n + 1]
            n += 2
            src = data[k]["src"]
            cur = table.get(k, {"src": src, "ko": src})["ko"]
            if (cur.count(old) < 1) if every else (cur.count(old) != 1):
                raise SystemExit(f"{tsv}:{n} id {k}: 원문 조각이 정확히 한 번 나와야 함 ({cur.count(old)}번): {old[:60]!r}")
            if src[0] in new and src[0] not in old:
                raise SystemExit(f"{tsv}:{n} id {k}: 번역 조각에 바깥 따옴표 {src[0]} 가 새로 들어감")
            table[k] = {"src": src, "ko": cur.replace(old, new)}
            continue
        if not line.strip() or line.startswith("#"):
            continue
        k, ko = line.split("\t", 1)
        if k not in data:
            raise SystemExit(f"{tsv}:{n} 없는 id {k}")
        src = data[k]["src"]
        if "\n" in src:
            raise SystemExit(f"{tsv}:{n} id {k}: 여러 줄 원문은 <<< 블록으로 번역하세요")
        check_quotes(ko, src[0], f"{tsv}:{n} id {k}")
        if k in table:
            raise SystemExit(f"{tsv}:{n} id {k} 중복")
        table[k] = {"src": src, "ko": src[0] + ko + src[-1]}
    # 앞뒤 공백 차이 경고 (다른 문자열과 이어 붙는 조각은 공백이 중요함)
    for k, v in table.items():
        sb, kb = v["src"][1:-1], v["ko"][1:-1]
        if not sb or not kb:
            continue
        for side, a, b in (("앞", sb[0], kb[0]), ("뒤", sb[-1], kb[-1])):
            if (a in " \t") != (b in " \t"):
                print(f"  경고: id {k} {side} 공백 다름: {v['src'][:40]!r} -> {v['ko'][:40]!r}")
    json.dump(table, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(table), "entries ->", out)


if __name__ == "__main__":
    main(*sys.argv[1:])
