<!-- : Begin batch script
@echo off
setlocal EnableDelayedExpansion
chcp 65001 > nul
cd %~dp0

:: IF script and executable exist, run the macro
if exist "submacros\natro_macro.ahk" (
	if exist "submacros\AutoHotkey32.exe" (
		if not [%~3]==[] (
			set /a "delay=%~3" 2>nul
			echo !delay!초 후 Natro Macro를 시작합니다.
			<nul set /p =아무 키나 누르면 바로 시작합니다 . . . 
			timeout /t !delay! >nul
		)
		start "" "%~dp0submacros\AutoHotkey32.exe" "%~dp0submacros\natro_macro.ahk" %*
		exit
	) else (set "exe_missing=1")
)

:: ELSE try to find .zip in common directories, extract, and run the macro
for /f "delims=#" %%E in ('"prompt #$E# & for %%E in (1) do rem"') do set "\e=%%E"
set cyan=%\e%[96m
set green=%\e%[92m
set purple=%\e%[95m
set red=%\e%[91m
set yellow=%\e%[93m
set reset=%\e%[0m

if "%exe_missing%" == "1" (
	echo %red%submacros\AutoHotkey32.exe 파일을 찾을 수 없습니다^^!%reset%
	echo %red%대부분 백신 프로그램이 파일을 삭제해서 생기는 문제입니다:%reset%
	echo %red% 1. 백신 프로그램을 끄세요 ^(또는 Natro Macro 폴더를 예외로 추가^)%reset%
	echo %red% 2. 매크로 압축을 다시 풀고 'submacros' 폴더에 AutoHotkey32.exe가 있는지 확인하세요%reset%
	echo %red% 3. START.bat을 실행하세요%reset%
	echo:
	echo %red%참고: Natro Macro와 AutoHotkey는 안전하며 Microsoft Defender와 함께 잘 작동합니다^^!%reset%
	echo %red%도움이 필요하면 Natro 디스코드 서버에 들어오세요: discord.gg/natromacro%reset%
	echo:
	<nul set /p "=%red%아무 키나 누르면 종료합니다 . . . %reset%"
	pause >nul
	exit
)

for %%a in (".\..") do set "grandparent=%%~nxa"
if not [!grandparent!] == [] (
	for /f "tokens=1,* delims=_" %%a in ("%grandparent%") do set "zip=%%b"
	if not [!zip!] == [] (
		call set str=%%zip:*.zip=%%
		call set zip=%%zip:!str!=%%
		if not [!zip!] == [] (
			echo %cyan%!zip! 파일을 찾는 중...%reset%
			cd %USERPROFILE%
			for %%a in ("Downloads","Downloads\Natro Macro","Desktop","Documents","OneDrive\Downloads","OneDrive\Downloads\Natro Macro","OneDrive\Desktop","OneDrive\Documents") do (
				if exist "%%~a\!zip!" (
					echo %cyan%%%~a 폴더에서 찾았습니다^^!%reset%
					echo:
					
					echo %purple%%USERPROFILE%\%%~a\!zip! 압축 푸는 중...%reset%
					for /f delims^=^ EOL^= %%g in ('cscript //nologo "%~f0?.wsf" "%USERPROFILE%\%%~a" "%USERPROFILE%\%%~a\!zip!"') do set "folder=%%g"
					echo %purple%압축 풀기 완료^^!%reset%
					echo:
					
					echo %yellow%!zip! 삭제 중...%reset%
					del /f /q "%USERPROFILE%\%%~a\!zip!" >nul
					echo %yellow%삭제 완료^^!%reset%
					echo:
					
					echo %green%압축 풀기 완료^^! 10초 후 Natro Macro를 시작합니다.%reset%
					<nul set /p =%green%아무 키나 누르면 바로 시작합니다 . . . %reset%
					timeout /t 10 >nul
					start "" "%USERPROFILE%\%%~a\!folder!\submacros\AutoHotkey32.exe" "%USERPROFILE%\%%~a\!folder!\submacros\natro_macro.ahk"
					exit
				)
			)
		) else (echo %red%오류: .zip 파일은 없는데 필수 파일이 빠져 있습니다^^!%reset%)
	) else (echo %red%오류: 압축을 풀지 않은 .zip 파일 이름을 알 수 없습니다^^!%reset%)
) else (echo %red%오류: 압축을 풀지 않은 .zip의 임시 폴더를 찾을 수 없습니다^^! ^(.bat의 상위 폴더 없음^)%reset%)

echo %red%Natro Macro 압축을 자동으로 풀 수 없습니다^^!%reset%
echo %red% - 이미 압축을 풀었다면 중요한 파일이 빠진 것이니 다시 압축을 푸세요.%reset%
echo %red% - 압축을 풀지 않았다면 압축 파일을 직접 풀어야 할 수 있습니다.%reset%
echo %red%도움이 필요하면 Natro 디스코드 서버에 들어오세요: discord.gg/natromacro%reset%
echo:
<nul set /p "=%red%아무 키나 누르면 종료합니다 . . . %reset%"
pause >nul
exit

----- Begin wsf script --->
<job><script language="VBScript">
set fso = CreateObject("Scripting.FileSystemObject")
set objShell = CreateObject("Shell.Application")
set FilesInZip = objShell.NameSpace(WScript.Arguments(1)).items
for each folder in FilesInZip
	WScript.Echo folder
next
objShell.NameSpace(WScript.Arguments(0)).CopyHere FilesInZip, 20
set fso = Nothing
set objShell = Nothing
</script></job>