<!--
  Natro Macro 한국어판 (비공식 번역)

Natro Macro 한국어판을 내려받아 주셔서 감사합니다!

매크로를 시작하려면 'START.bat' 을 실행하세요!

중요:
이 한국어판은 Natro Team 이 만든 공식 배포판이 아닙니다.
원본 Natro Macro 의 공식 배포처는 아래 두 곳뿐입니다.
 - GitHub: https://github.com/NatroTeam/NatroMacro
 - 디스코드: https://discord.gg/natromacro
한국어판 관련 문제는 원본 Natro Team 에 문의하지 말고 이 저장소의 이슈로 알려 주세요.
   한국어판 저장소: https://github.com/RBRSKR/NatroMacro

>>> 아래 내용은 무시하세요 <<<
-->

# Natro Macro 한국어판 (비공식)

[Natro Macro](https://github.com/NatroTeam/NatroMacro) v1.1.2 의 화면 문구를 한국어로 옮긴 **비공식 번역판**입니다.
로블록스 게임 **벌떼 시뮬레이터(Bee Swarm Simulator)** 용 오픈 소스 AutoHotkey 매크로입니다.

> [!IMPORTANT]
> 이 번역판은 Natro Team 이 만들거나 검토한 것이 아닙니다.
> 번역판에서 생긴 문제는 원본 Natro Team 이 아니라 [이 저장소의 이슈](https://github.com/RBRSKR/NatroMacro/issues)로 알려 주세요.
> 원본 영어판 안내는 [README.en.md](./README.en.md) 에 그대로 남겨 두었습니다.

## 🛠️ 설치

1. [Releases](https://github.com/RBRSKR/NatroMacro/releases/latest) 에서 `Natro_Macro_v1.1.2_KR.zip` 을 내려받습니다.
2. 압축을 풀고 안의 폴더로 들어갑니다.
3. `START.bat` 을 실행하고 매크로가 뜰 때까지 기다립니다.

윈도우 디스플레이 배율은 **100%** 여야 하고, 로블록스 '경험 언어'는 **영어(English)** 로 두어야 합니다.
매크로는 게임 화면의 영어 글자와 그림을 찾아서 움직이므로, 게임을 한국어로 바꾸면 제대로 작동하지 않습니다.

## 🌐 무엇을 번역했나요?

| 번역함 | 영어로 둠 (번역하면 매크로가 고장남) |
| --- | --- |
| 메인 창의 탭, 버튼, 체크박스, 라벨 | 드롭다운에서 고르는 값 (필드 이름 `Pine Tree`, 패턴 이름, `Walk`, `Center` 등) |
| `?` 도움말 창과 경고·확인 메시지 | 설정 파일(`settings/*.ini`)에 저장되는 값 |
| 트레이 메뉴, 업데이트 창, 하위 설정 창 | 상태 표시줄과 상태 기록 (`Traveling: ...` 등), 디스코드로 보내는 메시지 |
| 화분 타이머 창 (`PlanterTimers.ahk`) | 변수 이름, 함수 이름, 창 제목 등 코드 |
| `START.bat` 안내 문구 | 통계 이미지(`StatMonitor.ahk`) |
| 디스코드 봇 명령어 응답·도움말, 밤 감지 알림 (`Status.ahk`) | 디스코드 진행 상황 알림 (`Traveling: ...` 등, 매크로가 이 문장으로 알림 색과 멘션을 정함) |

필드 이름처럼 화면에서 영어로 보이는 값은 [용어집](./i18n/glossary.csv) 에서 한국어 이름을 확인할 수 있습니다.
예: `Pine Tree` = 소나무 숲, `Planter` = 화분, `Sprinkler` = 스프링클러

### 알려진 제한

- 단축키를 바꾸면 메인 창 아래쪽 시작/멈춤/정지 버튼 글자가 영어로 돌아갑니다. 매크로를 다시 시작하면 한국어로 표시됩니다.
- 매크로 안의 자동 업데이트는 원본 Natro Macro 의 새 버전을 알려 줍니다. 그 업데이트를 받으면 **영어판으로 바뀝니다.**

## 🔧 번역 작업 방법 (기여자용)

번역은 코드에 직접 손대지 않고, 문자열 리터럴만 바꾸는 도구로 적용합니다.

```
i18n/
├─ glossary.csv          벌떼 시뮬레이터 용어집 (영어 → 한국어)
├─ ko/natro_macro.tsv    파일별 번역표 (리터럴 id → 번역문)
├─ ko/PlanterTimers.tsv
└─ tools/
   ├─ ahk_strings.py     AutoHotkey v2 문자열 추출 / 적용 / 코드 동일성 검사
   ├─ build.py           번역표(TSV) → 적용용 JSON
   ├─ rebuild.py         원본(git 태그 v1.1.2)에서 번역본 전체를 다시 생성
   └─ validate.ps1       동봉된 AutoHotkey 로 문법 검사 (/validate)
```

번역표를 고친 뒤에는 저장소 최상위 폴더에서 아래 두 명령을 실행하세요.

```powershell
python -I i18n/tools/rebuild.py
```

```powershell
powershell -ExecutionPolicy Bypass -File i18n/tools/validate.ps1
```

`rebuild.py` 는 번역본에서 문자열을 모두 지웠을 때 원본과 한 글자도 다르지 않은지 검사합니다.
즉 변수 이름, 함수 이름, 로직이 바뀌지 않았음을 매번 확인합니다.

규칙:
1. 변수명, 함수명은 그대로 둡니다.
2. 화면에 보이기만 하는 문자열만 번역합니다. 비교·저장·전송에 쓰이는 문자열은 번역하지 않습니다.
3. `.ahk` 파일은 UTF-8 (BOM 포함) + CRLF, `START.bat` 은 BOM 없는 UTF-8 로 저장합니다.

## 📝 라이선스

원본: Copyright © [Natro Team](https://github.com/NatroTeam)
이 번역판도 원본과 같은 [GNU GPL v3.0](./LICENSE.md) 을 따릅니다. 변경 내역은 [TRANSLATION_NOTICE.md](./TRANSLATION_NOTICE.md) 를 보세요.
