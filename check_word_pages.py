import subprocess

ps_code = """
$Word = New-Object -ComObject Word.Application
$Word.Visible = $false
$Doc = $Word.Documents.Open('C:\\Users\\WIND 11\\Documents\\Marck\\Coding\\CASO-14---JML-automatizado\\Articulo_Inicial_Caso14.docx')
$p = $Doc.ComputeStatistics(2)
$w = $Doc.ComputeStatistics(0)
$Doc.Close($false)
$Word.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($Word) | Out-Null
Write-Output "PAGE_COUNT=$p WORD_COUNT=$w"
"""

with open("count.ps1", "w", encoding="utf-8") as f:
    f.write(ps_code)

res = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "count.ps1"], capture_output=True, text=True)
print(res.stdout)
if res.stderr:
    print("STDERR:", res.stderr)
