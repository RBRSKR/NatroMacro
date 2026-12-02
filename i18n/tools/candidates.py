"""번역 후보 리터럴 목록 출력 (사람이 검토해서 번역표를 만들기 위한 도구).

python -I candidates.py <extract.json> <out.txt> [시작줄] [끝줄]
출력 형식: id<TAB>줄<TAB>원문<TAB>문맥
"""
import json
import re
import sys

OPT_TOKEN = re.compile(
    r"^(?:[xywh][+-]?(?:p|s|m)?[+-]?\d*|r\d+|v\w+|c\w+|g\w+|[+-]\w+|Section|Center|Right|Left|Hidden|Disabled|Checked\d*|"
    r"Default|ReadOnly|Number|Limit\d*|Choose\d*|AltSubmit|Sort|Wrap|Border|BackgroundTrans|Background\w+|0x[0-9a-fA-F]+|"
    r"s\d+|w\d+|Bold|Norm|Underline|Italic|Strike|q\d|T\d+|Smooth|Vertical|Range[\d-]+|ToolWindow|AlwaysOnTop|Owner\w*|"
    r"E0x[0-9a-fA-F]+|Icon\d*|Left|Uppercase|Lowercase|Password\S*|Multi|NoTab|Group|Redraw|Tabstop|AltSubmit|Buttons|"
    r"HScroll|VScroll|NoHide|Hwnd|Theme|Resize|MinSize|MaxSize|SysMenu|Caption|LastFound|Disabled\d*)$",
    re.I,
)
SKIP_CTX = re.compile(
    r"Ini(Read|Write|Delete)|nm_setStatus|WinExist|WinActive|WinActivate|WinClose|WinWait|ahk_|RegRead|RegWrite|"
    r"DllCall|NumPut|NumGet|Gdip_|SendMessage|PostMessage|ImageSearch|RegExMatch|RegExReplace|Run\b|run\b|"
    r"Hotkey\(|Send\b|SendInput|FileAppend|FileRead|Http|discord|Discord|webhook|\.SetFont\(|SetFont"
)


def is_option_string(body):
    toks = body.replace("`n", " ").split()
    return bool(toks) and all(OPT_TOKEN.match(t) for t in toks)


def main(src, out, lo=0, hi=10**9):
    data = json.load(open(src, encoding="utf-8"))
    rows = []
    for x in data:
        if not (int(lo) <= x["line"] <= int(hi)):
            continue
        s = x["src"]
        body = s[1:-1]
        if not re.search(r"[A-Za-z]{2,}", body):
            continue
        if is_option_string(body):
            continue
        ctx = x["ctx"]
        ui = re.search(r"\.Add\(\"(Text|Button|CheckBox|GroupBox|Radio|Link|Tab)\"", ctx) or "MsgBox" in ctx or "ToolTip" in ctx
        if SKIP_CTX.search(ctx) and not ui:
            continue
        # 공백/문장부호가 없는 단일 단어는 UI 문맥에서만
        if not re.search(r"[ :!?.,()%]", body) and not ui:
            continue
        rows.append(f"{x['id']}\t{x['line']}\t{s.replace(chr(13), '').replace(chr(10), '⏎')}\t{ctx.replace(chr(13), '')[:110]}")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(rows))
    print(len(rows), "candidates")


if __name__ == "__main__":
    main(*sys.argv[1:])
