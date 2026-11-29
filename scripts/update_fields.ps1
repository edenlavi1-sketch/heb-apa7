<#
  update_fields.ps1 - open a .docx in Microsoft Word (Windows), refresh the
  table of contents and page-number fields, save it, and optionally export a PDF.

  Usage:
    powershell -NoProfile -File update_fields.ps1 -Docx C:\path\paper.docx [-Pdf C:\path\paper.pdf]

  Without Word, open the file and press Ctrl+A, F9 (Word asks to update fields
  on open because build_docx.py sets updateFields).
#>
param(
  [Parameter(Mandatory = $true)][string]$Docx,
  [string]$Pdf
)
$ErrorActionPreference = 'Stop'
$full = (Resolve-Path $Docx).Path
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  $doc = $word.Documents.Open($full, $false, $false)
  foreach ($toc in $doc.TablesOfContents) { $toc.Update() | Out-Null }
  $doc.Fields.Update() | Out-Null
  $doc.Save()
  if ($Pdf) {
    $pdfFull = [System.IO.Path]::GetFullPath($Pdf)
    $doc.ExportAsFixedFormat($pdfFull, 17)
    Write-Output "exported $pdfFull"
  }
  $doc.Close($false)
  Write-Output "updated $full"
}
finally {
  $word.Quit()
}
