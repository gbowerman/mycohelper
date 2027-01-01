!include "generated_version.nsh"

Name "Mycology Helper ${APP_VERSION}"
OutFile "MycoHelperSetup.exe"

VIProductVersion "${APP_VERSION}.0"
VIAddVersionKey "ProductName" "MycoHelper"
VIAddVersionKey "ProductVersion" "${APP_VERSION}"
VIAddVersionKey "FileDescription" "MycoHelper Installer"

; Install binaries separately from user data, which lives under
; $LOCALAPPDATA\MycoHelper\data and must survive uninstall/reinstall.
InstallDir "$LOCALAPPDATA\Programs\MycoHelper"
RequestExecutionLevel user

; Give the installer and uninstaller the same mushroom identity.
Icon "..\assets\mycohelper.ico"
UninstallIcon "..\assets\mycohelper.ico"

Page directory
Page instfiles

Section "Install"
    SetOutPath "$INSTDIR"

    ; Copy the contents of PyInstaller's one-folder build, not its
    ; enclosing directory. MycoHelper.exe will sit directly in $INSTDIR.
    File /r "..\dist\MycoHelper\*"

    WriteUninstaller "$INSTDIR\Uninstall.exe"
    CreateShortcut "$DESKTOP\Myco Helper.lnk" "$INSTDIR\MycoHelper.exe"

    ; Register a per-user uninstall entry and its application icon.
    WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\MycoHelper" "DisplayName" "Myco Helper"
    WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\MycoHelper" "DisplayVersion" "${APP_VERSION}"
    WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\MycoHelper" "UninstallString" "$\"$INSTDIR\Uninstall.exe$\""
    WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\MycoHelper" "DisplayIcon" "$INSTDIR\MycoHelper.exe"
SectionEnd

Section "Uninstall"
    DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\MycoHelper"
    Delete "$DESKTOP\Myco Helper.lnk"

    ; Delete only files from the build manifest; remove directories if empty.
    ; Never recursively remove an arbitrary user-selected install folder.
    !include "generated_uninstall.nsh"
SectionEnd
