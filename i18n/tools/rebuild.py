"""원본(git 태그 v1.1.2)에서 번역본을 다시 만든다.

python -I i18n/tools/rebuild.py            (저장소 최상위 폴더에서 실행)

i18n/ko/<이름>.tsv 마다 같은 이름의 스크립트를 원본에서 꺼내 번역표를 적용하고,
리터럴을 뺀 코드가 원본과 같은지 검사합니다.
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ahk_strings  # noqa: E402
import build  # noqa: E402

BASE = "v1.1.2"  # NatroTeam/NatroMacro 의 원본 태그
FILES = {  # 번역표 이름 -> 저장소 안 경로
    "natro_macro": "submacros/natro_macro.ahk",
    "PlanterTimers": "submacros/PlanterTimers.ahk",
    "StatMonitor": "submacros/StatMonitor.ahk",
    "Status": "submacros/Status.ahk",
    "background": "submacros/background.ahk",
    "Heartbeat": "submacros/Heartbeat.ahk",
}


def main():
    root = subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip()
    os.chdir(root)
    tmp = tempfile.mkdtemp()
    for name, path in FILES.items():
        tsv = f"i18n/ko/{name}.tsv"
        if not os.path.exists(tsv):
            continue
        orig = os.path.join(tmp, name + ".orig.ahk")
        with open(orig, "wb") as f:
            f.write(subprocess.check_output(["git", "-c", "core.autocrlf=false", "show", f"{BASE}:{path}"]))
        # git 저장소 안에서는 LF 로 저장될 수 있으므로 .gitattributes 규칙대로 CRLF 로 맞춘다
        data = open(orig, "rb").read()
        if b"\r\n" not in data:
            data = data.replace(b"\n", b"\r\n")
            open(orig, "wb").write(data)
        # 한글이 들어가므로 .ahk 는 UTF-8 BOM 을 붙여 인코딩을 명시한다
        bom = bytes([0xEF, 0xBB, 0xBF])
        if not data.startswith(bom):
            data = bom + data
        ext = os.path.join(tmp, name + ".json")
        table = os.path.join(tmp, name + ".ko.json")
        ahk_strings.cmd_extract(orig, ext)
        build.main(ext, tsv, table)
        with open(path, "wb") as f:
            f.write(data)
        ahk_strings.cmd_apply(path, table)
        if ahk_strings.cmd_check(orig, path):
            sys.exit(1)


if __name__ == "__main__":
    main()
