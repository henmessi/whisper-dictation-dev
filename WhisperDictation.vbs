Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "C:\Users\Hen Messika\A.KitHub\JAVIS PROJECTS\whisper-dictation"
WshShell.Run """venv\Scripts\pythonw.exe"" ""whisper_dictation.py""", 0, False
