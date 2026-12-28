Name "Mycology Helper"
OutFile "MycoHelperSetup.exe"

InstallDir "$LOCALAPPDATA\Programs\MycoHelper"

Page directory
Page instfiles

Section

SetOutPath "$INSTDIR"

File /r "..\dist\MycoHelper*"

WriteUninstaller "$INSTDIR\Uninstall.exe"

CreateShortcut "$DESKTOP\Myco Helper.lnk" "$INSTDIR\MycoHelper\MycoHelper.exe"

WriteRegStr HKCU \
"Software\Microsoft\Windows\CurrentVersion\Uninstall\MycoHelper" \
"DisplayName" \
"Myco Helper"

WriteRegStr HKCU \
"Software\Microsoft\Windows\CurrentVersion\Uninstall\MycoHelper" \
"UninstallString" \
"$INSTDIR\Uninstall.exe"

SectionEnd

Section "Uninstall"

DeleteRegKey HKCU \
"Software\Microsoft\Windows\CurrentVersion\Uninstall\MycoHelper"

Delete "$DESKTOP\Myco Helper.lnk"

RMDir /r "$INSTDIR"

SectionEnd