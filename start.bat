@echo off
chcp 65001 >nul
title VyrnCord — Analyseur Discord

:: Vérification Python
python --version >nul 2>&1
if errorlevel 1 (
    echo  ❌ Python introuvable. Lancez d'abord install.bat.
    pause
    exit /b 1
)

:: Vérification que discord.py est installé
python -c "import discord" >nul 2>&1
if errorlevel 1 (
    echo  ❌ Dépendances manquantes. Lancez d'abord install.bat.
    echo.
    pause
    exit /b 1
)

:: Lancement
python main.py

echo.
echo  Appuyez sur une touche pour fermer...
pause >nul