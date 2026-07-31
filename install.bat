@echo off
chcp 65001 >nul
title VyrnCord — Installation

echo.
echo ╔══════════════════════════════════════╗
echo ║           V y r n C o r d           ║
echo ║           Installation              ║
echo ╚══════════════════════════════════════╝
echo.

:: Vérification Python
echo [1/3] Vérification de Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo  ❌ Python n'est pas installé ou introuvable.
    echo.
    echo  Téléchargez Python 3.10+ sur https://www.python.org/downloads/
    echo  Cochez bien "Add Python to PATH" lors de l'installation.
    echo.
    pause
    exit /b 1
)
python --version
echo  ✅ Python détecté.
echo.

:: Vérification pip
echo [2/3] Vérification de pip...
pip --version >nul 2>&1
if errorlevel 1 (
    echo  ❌ pip introuvable. Réinstallez Python en cochant "Add Python to PATH".
    pause
    exit /b 1
)
echo  ✅ pip détecté.
echo.

:: Installation des dépendances
echo [3/3] Installation des dépendances...
echo.
pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo  ❌ Erreur lors de l'installation des dépendances.
    echo  Vérifiez votre connexion internet et relancez install.bat.
    echo.
    pause
    exit /b 1
)

echo.
echo ════════════════════════════════════════
echo  ✅ Installation terminée avec succès !
echo.
echo  Lancez VyrnCord avec : start.bat
echo ════════════════════════════════════════
echo.
pause