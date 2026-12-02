"""여러 줄 MsgBox 다음에 오는 제목 리터럴(id+1) 중 번역표에 없는 것을 출력.
python -I titles.py <extract.json> <ko.tsv>"""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
ext, tsv = sys.argv[1:3]
raw = open(tsv, encoding="utf-8").read()
done = set(re.findall(r"^(\d+)\t", raw, re.M)) | set(re.findall(r"^<<< (\d+)", raw, re.M))
d = json.load(open(ext, encoding="utf-8"))
for x in d:
    if "\n" in x["src"] and str(x["id"]) in done:
        for y in d[x["id"] + 1: x["id"] + 3]:
            if str(y["id"]) not in done and re.search(r"[A-Za-z]{2,}", y["src"]) and not re.match(r"^\"\s*(T\d+|Owner|0x)", y["src"]):
                print(f"{y['id']}\t{y['line']}\t{y['src'][:100]}")
                break
