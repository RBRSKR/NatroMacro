"""todo 목록을 번역표 초안 형식(원문 그대로)으로 출력. python -I dump.py <extract.json> <ko.tsv> 시작줄 끝줄"""
import json, re, sys, subprocess
sys.stdout.reconfigure(encoding="utf-8")
ext, tsv, lo, hi = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
raw = open(tsv, encoding="utf-8").read()
done = set(re.findall(r"^(\d+)\t", raw, re.M)) | set(re.findall(r"^<<< (\d+)", raw, re.M))
CTX = re.compile(r"MsgBox|Gui\(|\.Text :=|ToolTip|TrayTip|\.Add\(\"|Menu", re.I)
for x in json.load(open(ext, encoding="utf-8")):
    s = x["src"]
    if not (lo <= x["line"] <= hi) or str(x["id"]) in done: continue
    if not (CTX.search(x["ctx"]) or "\n" in s or x["ctx"].startswith(")")): continue
    b = s[1:-1].replace("\r", "")
    if not re.search(r"[A-Za-z]{2,}", b): continue
    if re.search(r"#(Include|NoTrayIcon|SingleInstance|Requires)|:=|\bGdip_|=>|\bDllCall\b|\bA_\w+", b): continue  # 생성되는 코드 조각
    if re.match(r"(x|y|w|h|\+|-| |settings|HBITMAP|Range|v[A-Z])", b) and "\n" not in b: continue
    if "\n" in b and (re.search(r"\b(Send|send|Loop|loop|Walk|Sleep|HyperSleep|nm_\w+|return)\b|[{}]", b) or not re.search(r"[A-Za-z]{3,} [A-Za-z]{2,}", b)): continue
    if "\n" not in b and not re.search(r"[ :!?.,%@(]", b): continue
    if re.fullmatch(r"[\s+-]*(\+?(AlwaysOnTop|Owner|MinimizeBox|Border|ToolWindow|Redraw|Resize|Icon\w*|T\d+)\s*|0x\w+\s*)+", b): continue
    if "\n" in b:
        print(f"<<< {x['id']}\n{b}\n>>>")
    else:
        print(f"{x['id']}\t{b}")
