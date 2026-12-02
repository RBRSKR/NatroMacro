"""줄 범위 안의 글자가 든 리터럴을 id 와 함께 출력 (번역표 작성용).

python -I lines.py <extract.json> <시작줄> <끝줄>
"""
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ext, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
for x in json.load(open(ext, encoding="utf-8")):
    if lo <= x["line"] <= hi and re.search(r"[A-Za-z]{2,}", x["src"]):
        print(f"{x['id']}\t{x['line']}\t{x['src'].replace(chr(13), '').replace(chr(10), '⏎')[:300]}")
