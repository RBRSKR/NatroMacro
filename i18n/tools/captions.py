"""Gui .Add("Text|Button|CheckBox|GroupBox|Radio", 옵션, 글자) 의 '글자' 인자에 있는 리터럴 중
번역표에 아직 없는 것을 출력. python -I captions.py <extract.json> <ko.tsv>"""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
ext, tsv = sys.argv[1:3]
done = set(l.split("\t")[0] for l in open(tsv, encoding="utf-8") if "\t" in l)
done |= set(re.findall(r"^<<< (\d+)", open(tsv, encoding="utf-8").read(), re.M))
TYPES = ("text", "button", "checkbox", "groupbox", "radio")
for x in json.load(open(ext, encoding="utf-8")):
    if str(x["id"]) in done or not re.search(r"[A-Za-z]{2,}", x["src"]):
        continue
    left = x["ctx"].split("⟦…⟧")[0]
    for m in re.finditer(r'\.Add\(\s*"(\w+)"', left):
        if m.group(1).lower() not in TYPES:
            continue
        seg, depth, commas, q = left[m.end():], 1, 0, None
        for ch in seg:
            if q:
                if ch == q: q = None
                continue
            if ch in "\"'": q = ch
            elif ch in "([": depth += 1
            elif ch in ")]":
                depth -= 1
                if depth == 0: break
            elif ch == "," and depth == 1: commas += 1
        else:
            if commas == 2:
                print(f"{x['id']}\t{x['line']}\t{x['src'][:90]}")
                break
