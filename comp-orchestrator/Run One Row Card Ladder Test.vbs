Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
appDir = fso.GetParentFolderName(WScript.ScriptFullName)
rootDir = fso.GetParentFolderName(appDir)
pythonw = "C:\Users\User\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\pythonw.exe"
app = fso.BuildPath(appDir, "app.py")
testWorkbook = fso.BuildPath(rootDir, "outputs\cardladder-one-row-test.xlsx")
shell.CurrentDirectory = appDir
shell.Run """" & pythonw & """ """ & app & """ --workbook """ & testWorkbook & """ --sheet 612026", 0, False
