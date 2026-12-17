@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Build By Yourself
echo ===== Build By Yourself =====
set "DEST=%USERPROFILE%\Desktop\ThaMedia Downloader Made by fedevkq0"

where ffmpeg >nul 2>nul || winget install -e --id Gyan.FFmpeg || goto error
where deno >nul 2>nul || winget install -e --id DenoLand.Deno || goto error

py -m pip install -U -r requirements.txt pyinstaller || goto error
py -m PyInstaller --noconfirm --onefile --windowed --name PirateEveryVideo --icon logo.ico --add-data "logo.ico;." --add-data "sword.cur;." --add-data "UwU.cur;." --add-data "banner.png;." --add-data "logo.png;." --collect-submodules gallery_dl --collect-all yt_dlp_ejs --collect-all curl_cffi media_downloader.py || goto error

if not exist "%DEST%" mkdir "%DEST%"
copy /Y "dist\PirateEveryVideo.exe" "%DEST%\♱ Pirate Every video ♱.exe" || goto error
echo Done: the app is in "%DEST%"
echo If FFmpeg or Deno were just installed, restart your PC.
pause
exit /b

:error
echo Something went wrong, read the messages above.
pause
