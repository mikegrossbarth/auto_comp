Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
appDir = fso.GetParentFolderName(WScript.ScriptFullName)
pythonw = "C:\Users\User\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\pythonw.exe"
app = fso.BuildPath(appDir, "app.py")
shell.CurrentDirectory = appDir
shell.Run """" & pythonw & """ """ & app & """", 0, False
