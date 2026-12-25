; Packt das kleine Python und das Programm in eine einzige Datei. Aufgerufen von bauen.sh:
;   makensis -DINHALT=<Ordner mit "python" und "programm.pyzw"> -DZIEL=<Pfad der .exe> -DNAME=<Name in Windows> darf-ich.nsi
; Beim Öffnen entpackt sie beides in einen temporären Ordner, startet einrichten.py und löscht den Ordner wieder.
Unicode true
Target amd64-unicode
Name "${NAME}"
OutFile "${ZIEL}"
Icon "..\programm\static\symbol.ico"
RequestExecutionLevel user
ManifestDPIAware true
ManifestSupportedOS all
SetCompressor /SOLID lzma
SilentInstall silent
VIProductVersion "1.0.0.0"
VIAddVersionKey "ProductName" "${NAME}"
VIAddVersionKey "FileDescription" "Darf ich? IT-Helfer, der immer zuerst fragt"
VIAddVersionKey "FileVersion" "1.0"

Section
  InitPluginsDir
  Banner::show /NOUNLOAD "Darf ich? ..."
  SetOutPath "$PLUGINSDIR\d"
  File /r "${INHALT}\*.*"
  Banner::destroy
  ExecWait '"$PLUGINSDIR\d\python\pythonw.exe" "$PLUGINSDIR\d\programm.pyzw" "$EXEPATH"'
  SetOutPath "$TEMP"
SectionEnd
