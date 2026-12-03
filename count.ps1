
$Word = New-Object -ComObject Word.Application
$Word.Visible = $false
$Doc = $Word.Documents.Open('C:\Users\WIND 11\Documents\Marck\Coding\CASO-14---JML-automatizado\Articulo_Inicial_Caso14.docx')
$p = $Doc.ComputeStatistics(2)
$w = $Doc.ComputeStatistics(0)
$Doc.Close($false)
$Word.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($Word) | Out-Null
Write-Output "PAGE_COUNT=$p WORD_COUNT=$w"
