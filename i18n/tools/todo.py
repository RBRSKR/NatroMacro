"""번역표에 없는 MsgBox / Gui 제목 / .Text := / ToolTip / 메뉴 문맥 리터럴 출력.
python -I todo.py <extract.json> <ko.tsv> [시작줄] [끝줄]"""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
ext, tsv = sys.argv[1:3]
lo, hi = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 10**9)
raw = open(tsv, encoding="utf-8").read()
done = set(re.findall(r"^(\d+)\t", raw, re.M)) | set(re.findall(r"^<<< (\d+)", raw, re.M))
CTX = re.compile(r"MsgBox|Msgbox|msgbox|Gui\(|\.Text :=|ToolTip|Tooltip|TrayTip|\.Add\(\"|Menu", re.I)
SKIP = re.compile(r'^["\'](Yes|No|OK|Cancel|Timeout|Owner|Click|Change|Close|Escape|Size|ContextMenu|Tahoma|Text|Button|Picture|Edit|CheckBox|GroupBox|UpDown|DropDownList|Slider|Link|Radio)["\']$')
for x in json.load(open(ext, encoding="utf-8")):
    if not (lo <= x["line"] <= hi) or str(x["id"]) in done:
        continue
    s = x["src"]
    if not re.search(r"[A-Za-z]{2,}", s) or SKIP.match(s):
        continue
    body = s[1:-1]
    if re.fullmatch(r"[\s+-]*(?:[xywhr][+-]?[ps]?[+-]?\d*|v\w+|c\w+|\+?\w*(?:Trans|Center|Hidden|Disabled|Checked|AlwaysOnTop|Border|Owner|MinimizeBox|ToolWindow|Resize|Caption|OwnDialogs|Section|Default|Wrap|Right|Left|Number|ReadOnly)\w*|0x\w+|Limit\d*|Range\S*|[sw]\d+|Bold|Norm|Underline|E0x\w+|\s)*", body, re.I):
        continue
    if CTX.search(x["ctx"]) or "\n" in s:
        print(f"{x['id']}\t{x['line']}\t{s.replace(chr(13),'').replace(chr(10),'⏎')[:160]}")
