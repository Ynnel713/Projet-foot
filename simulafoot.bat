@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
title Simulafoot

rem Lanceur du poste local (decision du 01/12/2026) : API FastAPI (port 8000)
rem et PWA React (Vite, port 5173), puis ouverture du navigateur.
rem Python passe par .venv\Scripts\python.exe -m ... : "uv run" est bloque
rem par le Controle intelligent des applications (docs\agents\poste-pc.md).

if not exist ".venv\Scripts\python.exe" (
  echo Environnement Python absent : .venv\Scripts\python.exe
  echo Creer avec : py -3.12 -m venv .venv  puis  uv sync
  pause
  exit /b 1
)
if not exist "ui\node_modules" (
  echo Dependances de l'interface absentes : lancer "npm install" dans ui
  pause
  exit /b 1
)

echo ============================================================
echo  Simulafoot - etat du dossier lance
echo ============================================================
for /f "delims=" %%b in ('git rev-parse --abbrev-ref HEAD') do echo  Branche        : %%b
for /f "delims=" %%c in ('git log -1 "--format=%%h  %%cd  %%s" "--date=format:%%d/%%m/%%Y %%H:%%M"') do echo  Dernier commit : %%c
for /f %%n in ('git status --porcelain --untracked-files^=no ^| find /c /v ""') do echo  Fichiers modifies non commites : %%n
echo ============================================================

start "Simulafoot API" /d "%~dp0" cmd /k ".venv\Scripts\python.exe -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload"
start "Simulafoot UI" /d "%~dp0ui" cmd /k "npm run dev"

echo Ouverture du navigateur dans 5 s (fermer les deux fenetres pour arreter).
timeout /t 5 /nobreak >nul
start "" "http://localhost:5173"
timeout /t 10
