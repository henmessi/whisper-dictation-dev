$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("C:\Users\Hen Messika\Desktop\Whisper Dictation.lnk")
$Shortcut.TargetPath = "C:\Users\Hen Messika\A.KitHub\JAVIS PROJECTS\whisper-dictation\venv\Scripts\pythonw.exe"
$Shortcut.Arguments = "`"C:\Users\Hen Messika\A.KitHub\JAVIS PROJECTS\whisper-dictation\whisper_dictation.py`""
$Shortcut.WorkingDirectory = "C:\Users\Hen Messika\A.KitHub\JAVIS PROJECTS\whisper-dictation"
$Shortcut.IconLocation = "C:\Users\Hen Messika\A.KitHub\JAVIS PROJECTS\whisper-dictation\assets\app.ico"
$Shortcut.Save()
Write-Host "Shortcut created on Desktop!"
