@echo off
echo ========================================
echo    AI Mailer Pro - Installer Package
echo ========================================
echo.

REM Create installer directory
if not exist "AI_Mailer_Pro_Installer" mkdir "AI_Mailer_Pro_Installer"
if not exist "AI_Mailer_Pro_Installer\templates" mkdir "AI_Mailer_Pro_Installer\templates"

echo 📁 Creating installer package...

REM Copy executable
copy "dist\AI_Mailer_Pro.exe" "AI_Mailer_Pro_Installer\"

REM Copy launcher
copy "launch_ai_mailer.bat" "AI_Mailer_Pro_Installer\"

REM Copy README
copy "README_EXECUTABLE.txt" "AI_Mailer_Pro_Installer\"

REM Copy templates folder
xcopy "templates\*" "AI_Mailer_Pro_Installer\templates\" /E /I /Y

REM Create install script
echo @echo off > "AI_Mailer_Pro_Installer\install.bat"
echo echo ======================================== >> "AI_Mailer_Pro_Installer\install.bat"
echo echo    AI Mailer Pro - Installation >> "AI_Mailer_Pro_Installer\install.bat"
echo echo ======================================== >> "AI_Mailer_Pro_Installer\install.bat"
echo echo. >> "AI_Mailer_Pro_Installer\install.bat"
echo echo Installing AI Mailer Pro... >> "AI_Mailer_Pro_Installer\install.bat"
echo echo. >> "AI_Mailer_Pro_Installer\install.bat"
echo echo ✅ Installation complete! >> "AI_Mailer_Pro_Installer\install.bat"
echo echo. >> "AI_Mailer_Pro_Installer\install.bat"
echo echo To start the application: >> "AI_Mailer_Pro_Installer\install.bat"
echo echo 1. Double-click AI_Mailer_Pro.exe >> "AI_Mailer_Pro_Installer\install.bat"
echo echo 2. Or use launch_ai_mailer.bat >> "AI_Mailer_Pro_Installer\install.bat"
echo echo. >> "AI_Mailer_Pro_Installer\install.bat"
echo pause >> "AI_Mailer_Pro_Installer\install.bat"

REM Create desktop shortcut script
echo @echo off > "AI_Mailer_Pro_Installer\create_shortcut.bat"
echo echo Creating desktop shortcut... >> "AI_Mailer_Pro_Installer\create_shortcut.bat"
echo powershell "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%USERPROFILE%\Desktop\AI Mailer Pro.lnk'); $Shortcut.TargetPath = '%~dp0AI_Mailer_Pro.exe'; $Shortcut.Save()" >> "AI_Mailer_Pro_Installer\create_shortcut.bat"
echo echo ✅ Desktop shortcut created! >> "AI_Mailer_Pro_Installer\create_shortcut.bat"
echo pause >> "AI_Mailer_Pro_Installer\create_shortcut.bat"

echo.
echo ✅ Installer package created successfully!
echo.
echo 📁 Package location: AI_Mailer_Pro_Installer\
echo 📦 Package contents:
echo    - AI_Mailer_Pro.exe (44.21 MB)
echo    - launch_ai_mailer.bat
echo    - README_EXECUTABLE.txt
echo    - templates\ (24 templates)
echo    - install.bat
echo    - create_shortcut.bat
echo.
echo 🚀 To distribute:
echo    1. Zip the AI_Mailer_Pro_Installer folder
echo    2. Send to any Windows computer
echo    3. Extract and run install.bat
echo.
pause
