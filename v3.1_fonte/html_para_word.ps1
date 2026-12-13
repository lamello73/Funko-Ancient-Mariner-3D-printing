# Converte o HTML do LEIA-ME em documento Word (.docx e .doc) usando o Microsoft Word instalado.
#   powershell -File html_para_word.ps1 <entrada.html> <pasta_imagens> <saida_sem_extensao> [pdf_de_conferencia] [texto_do_cabecalho]
param([string]$Html, [string]$ImgDir, [string]$OutBase, [string]$Pdf = "", [string]$Header = "The Ancient Mariner — v3.1 para FDM (PLA)")
$ErrorActionPreference = "Stop"

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($Html, $false, $false, $false)
    $word.ActiveWindow.View.Type = 3                     # layout de impressao

    # pagina A4, margens de 2 cm
    $ps = $doc.PageSetup
    $ps.PaperSize = 7
    foreach ($m in "TopMargin", "BottomMargin", "LeftMargin", "RightMargin") { $ps.$m = $word.CentimetersToPoints(2) }

    # tabelas: largura da pagina, bordas, cabecalho repetido, sem quebrar linhas entre paginas
    foreach ($t in $doc.Tables) {
        $t.AutoFitBehavior(1)                            # ajustar ao conteudo...
        $t.AutoFitBehavior(2)                            # ...e depois a largura da janela
        $t.Borders.Enable = $true
        $t.Rows.Item(1).HeadingFormat = $true
        $t.Rows.AllowBreakAcrossPages = $false
        $t.Range.ParagraphFormat.SpaceBefore = 0
        $t.Range.ParagraphFormat.SpaceAfter = 0
    }

    # imagens: paragrafos [[IMG:arquivo|legenda]]
    $marks = @()
    foreach ($p in $doc.Paragraphs) { if ($p.Range.Text -match '^\[\[IMG:([^|]+)\|(.*)\]\]') { $marks += ,@($p, $Matches[1], $Matches[2]) } }
    [array]::Reverse($marks)
    foreach ($mk in $marks) {
        $p = $mk[0]; $file = Join-Path $ImgDir $mk[1]; $cap = $mk[2]
        # imagem e legenda no mesmo paragrafo, separadas por quebra de linha (nao cria paragrafos novos)
        $p.Style = -1                                    # Normal
        $p.OutlineLevel = 10                             # corpo de texto: fica fora do sumario
        $r = $p.Range; [void]$r.MoveEnd(1, -1); $r.Text = $cap
        $start = $p.Range.Start
        $pic = $doc.InlineShapes.AddPicture($file, $false, $true, $doc.Range($start, $start))
        $pic.LockAspectRatio = -1
        $pic.Width = $word.CentimetersToPoints(13)
        if ($pic.Height -gt $word.CentimetersToPoints(10)) { $pic.Height = $word.CentimetersToPoints(10) }
        $doc.Range($pic.Range.End, $pic.Range.End).InsertAfter([string][char]11)
        $c = $doc.Range($pic.Range.End + 1, $p.Range.End - 1)
        $c.Font.Name = "Calibri"; $c.Font.Italic = $true; $c.Font.Size = 9; $c.Font.Color = 0x595959
        $p.Alignment = 1
        $p.KeepTogether = $true
        $p.SpaceBefore = 6; $p.SpaceAfter = 12
    }

    # titulos sempre junto do conteudo seguinte
    foreach ($p in $doc.Paragraphs) { if ($p.OutlineLevel -lt 10) { $p.KeepWithNext = $true } }

    # sumario logo apos o titulo
    $title = $doc.Paragraphs.Item(1).Range
    $title.InsertParagraphAfter()
    $h = $doc.Paragraphs.Item(2).Range; [void]$h.MoveEnd(1, -1); $h.Text = "Sumário"
    $doc.Paragraphs.Item(2).Style = -1; $doc.Paragraphs.Item(2).OutlineLevel = 10
    $h = $doc.Paragraphs.Item(2).Range
    $h.Font.Name = "Calibri"; $h.Font.Bold = $true; $h.Font.Size = 13; $h.Font.Color = 0x975530
    $h.InsertParagraphAfter()
    $tocR = $doc.Paragraphs.Item(3).Range
    foreach ($s in -20, -21) { $doc.Styles.Item($s).Font.Name = "Calibri"; $doc.Styles.Item($s).Font.Size = 11 }
    [void]$doc.TablesOfContents.Add($tocR, $true, 2, 2)
    $doc.TablesOfContents.Item(1).Update()

    # cabecalho e rodape
    $sec = $doc.Sections.Item(1)
    $hdr = $sec.Headers.Item(1).Range
    $hdr.Text = $Header
    $hdr.Font.Name = "Calibri"; $hdr.Font.Size = 8; $hdr.Font.Color = 0x808080; $hdr.ParagraphFormat.Alignment = 2
    [void]$sec.Footers.Item(1).PageNumbers.Add(1)
    $sec.Footers.Item(1).Range.Font.Name = "Calibri"; $sec.Footers.Item(1).Range.Font.Size = 9
    $doc.TablesOfContents.Item(1).Update()

    $doc.SaveAs2("$OutBase.docx", 16)
    if ($Pdf) { $doc.ExportAsFixedFormat($Pdf, 17) }
    $doc.SaveAs2("$OutBase.doc", 0)
    $doc.Close($false)
    "WORD OK"
} finally {
    $word.Quit()
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($word)
}
