@echo off
REM LegalGPT GitHub Setup Script
REM This script connects your local repository to GitHub

echo.
echo ============================================
echo LegalGPT GitHub Connection Setup
echo ============================================
echo.

REM Colors for output
for /F %%A in ('echo prompt $H ^| cmd') do set "BS=%%A"

echo Step 1: Create GitHub Repository
echo ===================================
echo Please follow these steps:
echo.
echo 1. Go to https://github.com/new
echo 2. Create a new repository with:
echo    - Repository name: LegalGPT
echo    - Description: AI-Powered Legal Assistant with RAG
echo    - Public (recommended for portfolio)
echo    - DO NOT initialize with README, .gitignore, or license
echo.
echo 3. Copy your repository URL
echo    (It will look like: https://github.com/YOUR_USERNAME/LegalGPT.git)
echo.
echo 4. Come back and enter your GitHub username and token/password
echo.
pause

setlocal enabledelayedexpansion

REM Ask for GitHub credentials
set /p GITHUB_USERNAME="Enter your GitHub username: "
set /p GITHUB_TOKEN="Enter your GitHub personal access token or password: "

if "%GITHUB_USERNAME%"=="" (
    echo Error: GitHub username is required
    exit /b 1
)

if "%GITHUB_TOKEN%"=="" (
    echo Error: GitHub token is required
    exit /b 1
)

set GITHUB_REPO_URL=https://!GITHUB_USERNAME!:!GITHUB_TOKEN!@github.com/!GITHUB_USERNAME!/LegalGPT.git

echo.
echo Step 2: Adding Remote Repository
echo ==================================

cd /d "C:\Users\BHAVESH\Downloads\LegalGPT_Project\LegalGPT"

REM Add remote origin
git remote add origin %GITHUB_REPO_URL%

if errorlevel 1 (
    echo Note: Remote might already exist, updating...
    git remote set-url origin %GITHUB_REPO_URL%
)

echo [OK] Remote repository configured
echo.

echo Step 3: Pushing to GitHub
echo ==========================
echo This will upload your project to GitHub...
echo.

git branch -M main
if errorlevel 1 (
    echo Warning: Could not rename branch to main
)

git push -u origin main

if errorlevel 1 (
    echo.
    echo ERROR: Failed to push to GitHub
    echo Please check your credentials and try again
    exit /b 1
)

echo.
echo ============================================
echo SUCCESS! Project uploaded to GitHub!
echo ============================================
echo.
echo Your repository is now available at:
echo https://github.com/!GITHUB_USERNAME!/LegalGPT
echo.
echo Recommended Next Steps:
echo 1. Add repository topics on GitHub (AI, Legal, RAG, LangChain, Flask)
echo 2. Share your GitHub link in the submission
echo 3. Verify all files are present on GitHub
echo.
pause
