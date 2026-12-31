Unicode true
Name "SonoDesk Pilot 04"
OutFile "dist/SonoDesk-Setup.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\SonoDeskPilot"
SetCompress off
CRCCheck force
Page license
LicenseData "LFM-LICENSE"
Page components
Page instfiles
Section "SonoDesk • local CPU runtime + model" main
 SectionIn RO
 SetOutPath "$INSTDIR"
 File /r "build/win/*"
 File "history.py" "Inter.ttf" "design.py" "access.py" "app.py" "engine.py" "voice.py" "desktop.py" "config.ini" "sonoscribe2_prompt.txt" "*-LICENSE" "tinyasr.wasm" "*.gz" "Guide.html" "build/worksheet.png"
 WriteUninstaller "$INSTDIR\Uninstall.exe"
 CreateShortcut "$DESKTOP\SonoDesk.lnk" "$INSTDIR\pythonw.exe" '"$INSTDIR\app.py"'
 CreateDirectory "$SMPROGRAMS\SonoDesk"
 CreateShortcut "$SMPROGRAMS\SonoDesk\SonoDesk.lnk" "$INSTDIR\pythonw.exe" '"$INSTDIR\app.py"'
 CreateShortcut "$SMPROGRAMS\SonoDesk\Guide.lnk" "$INSTDIR\Guide.html"
 CreateShortcut "$SMPROGRAMS\SonoDesk\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
SectionEnd
Section /o "Start in system tray at login" start
 CreateShortcut "$SMSTARTUP\SonoDesk.lnk" "$INSTDIR\pythonw.exe" '"$INSTDIR\app.py" --silent'
SectionEnd
Section "Uninstall"
 Delete "$DESKTOP\SonoDesk.lnk"
 Delete "$SMSTARTUP\SonoDesk.lnk"
 Delete "$SMPROGRAMS\SonoDesk\*.lnk"
 RMDir "$SMPROGRAMS\SonoDesk"
 Delete "$INSTDIR\Uninstall.exe"
 !include "build/remove.nsh"
 RMDir "$INSTDIR"
SectionEnd
