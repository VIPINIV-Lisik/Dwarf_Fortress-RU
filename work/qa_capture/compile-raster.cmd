@echo off
setlocal
call "%ProgramFiles(x86)%\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
if errorlevel 1 exit /b 1
lib.exe /NOLOGO /MACHINE:X64 /DEF:SDL2.def /OUT:SDL2.lib
if errorlevel 1 exit /b 1
lib.exe /NOLOGO /MACHINE:X64 /DEF:SDL2_image.def /OUT:SDL2_image.lib
if errorlevel 1 exit /b 1
cl.exe /nologo /W4 /WX /O2 /MT /LD /std:c17 raster.c SDL2.lib SDL2_image.lib /link /OUT:hd-snapshot.dll
