# 번역된 스크립트 문법 검사: 동봉된 AutoHotkey32.exe /validate 로 실행 없이 검사만 합니다.
# 사용법: powershell -File i18n\tools\validate.ps1 [파일...]   (인자 없으면 submacros\*.ahk 전부)
param([string[]]$Files)
$root = Split-Path (Split-Path $PSScriptRoot)
$exe = Join-Path $root "submacros\AutoHotkey32.exe"
if (-not $Files) { $Files = Get-ChildItem (Join-Path $root "submacros\*.ahk") | ForEach-Object FullName }
$tmp = [IO.Path]::GetTempFileName()
$fail = 0
foreach ($f in $Files) {
    $full = (Resolve-Path $f).Path
    $p = Start-Process -FilePath $exe -ArgumentList '/ErrorStdOut', '/validate', "`"$full`"" -NoNewWindow -Wait -PassThru -RedirectStandardError $tmp
    if ($p.ExitCode -eq 0) { "OK   $(Split-Path $full -Leaf)" }
    else { $fail++; "FAIL $(Split-Path $full -Leaf) (exit $($p.ExitCode))"; Get-Content $tmp -Encoding UTF8 }
}
Remove-Item $tmp
exit $fail
