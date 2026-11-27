[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [string]$InputPath,

    [Parameter(Position = 1)]
    [string]$OutputDocx,

    [string]$OutputJson,

    [string]$OutputText,

    [string]$MacroName = "MTCommand_TeXToggle",

    [switch]$Visible,

    [switch]$SkipVerification
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Get-AbsolutePath {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path
    )

    if ([System.IO.Path]::IsPathRooted($Path)) {
        return [System.IO.Path]::GetFullPath($Path)
    }

    return [System.IO.Path]::GetFullPath((Join-Path (Get-Location) $Path))
}

function Get-MathTypeObjectCount {
    param(
        [Parameter(Mandatory = $true)]
        $Document
    )

    $count = 0

    for ($index = 1; $index -le $Document.InlineShapes.Count; $index++) {
        $shape = $null
        try {
            $shape = $Document.InlineShapes.Item($index)
            $progId = [string]$shape.OLEFormat.ProgID
            if ($progId -match '^Equation\.DSMT') {
                $count++
            }
        }
        catch {
        }
        finally {
            if ($null -ne $shape) {
                [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($shape)
            }
        }
    }

    for ($index = 1; $index -le $Document.Shapes.Count; $index++) {
        $shape = $null
        try {
            $shape = $Document.Shapes.Item($index)
            $progId = [string]$shape.OLEFormat.ProgID
            if ($progId -match '^Equation\.DSMT') {
                $count++
            }
        }
        catch {
        }
        finally {
            if ($null -ne $shape) {
                [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($shape)
            }
        }
    }

    return $count
}

function Get-FormulaMarkerCount {
    param(
        [AllowEmptyString()]
        [string]$Text
    )

    $displayPattern = '\\\[(?s:.*?)\\\]'
    $inlinePattern = '(?<!\\)\$(?!\$)(?:\\.|[^$\r\n])+?\$(?!\$)'

    $displayCount = [System.Text.RegularExpressions.Regex]::Matches($Text, $displayPattern).Count
    $inlineCount = [System.Text.RegularExpressions.Regex]::Matches($Text, $inlinePattern).Count

    return [pscustomobject]@{
        Inline = $inlineCount
        Display = $displayCount
        Total = $inlineCount + $displayCount
    }
}

function Invoke-MathTypeToggle {
    param(
        [Parameter(Mandatory = $true)]
        $Word,

        [Parameter(Mandatory = $true)]
        [string]$PreferredMacroName
    )

    $macroCandidates = @(
        $PreferredMacroName,
        "MathTypeCommands.UILib.$PreferredMacroName"
    ) | Select-Object -Unique

    $errors = [System.Collections.Generic.List[string]]::new()
    foreach ($candidate in $macroCandidates) {
        try {
            [void]$Word.Run($candidate)
            return $candidate
        }
        catch {
            $errors.Add("$candidate -> $($_.Exception.Message)")
        }
    }

    throw ("MathType's Toggle TeX macro could not be executed. Check that the MathType Word add-in is enabled and macros are allowed. Attempts: " + ($errors -join ' | '))
}

function Get-NativeMathTypeNumberInfo {
    param(
        [Parameter(Mandatory = $true)]
        $Paragraph
    )

    $outerCode = $null
    $outerPosition = $null
    $nestedResults = @{}

    for ($fieldIndex = 1; $fieldIndex -le $Paragraph.Range.Fields.Count; $fieldIndex++) {
        $field = $null
        $fieldCodeRange = $null
        $fieldResult = $null
        try {
            $field = $Paragraph.Range.Fields.Item($fieldIndex)
            $fieldCodeRange = $field.Code
            $fieldCode = ([string]$fieldCodeRange.Text).Trim()

            if ($fieldCode -match '(?i)^MACROBUTTON\s+MTPlaceRef\b') {
                $outerCode = $fieldCode
                $outerPosition = [int]$fieldCodeRange.Start
                continue
            }

            if ($fieldCode -match '(?i)^SEQ\s+(?:MTEqn|MTChap|MTSec)\b') {
                $fieldResult = $field.Result
                $normalizedCode = [System.Text.RegularExpressions.Regex]::Replace(
                    $fieldCode,
                    '\s+',
                    ' '
                )
                $nestedResults[$normalizedCode] = [string]$fieldResult.Text
            }
        }
        finally {
            foreach ($comObject in @($fieldResult, $fieldCodeRange, $field)) {
                if ($null -ne $comObject -and [System.Runtime.InteropServices.Marshal]::IsComObject($comObject)) {
                    [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($comObject)
                }
            }
        }
    }

    if ($null -eq $outerPosition) {
        return $null
    }

    # A MathType equation number is stored as the display text of a
    # MACROBUTTON field. Word therefore reports an empty Field.Result for
    # the outer field. Resolve the nested MTEqn/MTChap/MTSec fields inside
    # its code to recover the number exactly as displayed, e.g. "(1-2)".
    $displayText = [System.Text.RegularExpressions.Regex]::Replace(
        $outerCode,
        '(?i)^\s*MACROBUTTON\s+MTPlaceRef(?:\s+\\\*\s+\w+)*\s*',
        ''
    )
    $nestedPattern = [System.Text.RegularExpressions.Regex]::new(
        "\x13([^\x15]*)\x15"
    )
    $displayText = $nestedPattern.Replace(
        $displayText,
        [System.Text.RegularExpressions.MatchEvaluator]{
            param($match)
            $nestedCode = [System.Text.RegularExpressions.Regex]::Replace(
                $match.Groups[1].Value.Trim(),
                '\s+',
                ' '
            )
            if ($nestedCode -match '(?i)\\h\b') {
                return ''
            }
            if ($nestedResults.ContainsKey($nestedCode)) {
                return [string]$nestedResults[$nestedCode]
            }
            return ''
        }
    )
    $displayText = [System.Text.RegularExpressions.Regex]::Replace(
        $displayText,
        '[\x13-\x15]',
        ''
    ).Trim()

    return [pscustomobject]@{
        Position = $outerPosition
        Number = $displayText
    }
}

function Get-FormulaRecords {
    param(
        [Parameter(Mandatory = $true)]
        $Document
    )

    $records = [System.Collections.Generic.List[object]]::new()
    $formulaIndex = 1
    $displayRegex = [System.Text.RegularExpressions.Regex]::new(
        '\\\[(?s:(.*?))\\\]'
    )
    $inlineRegex = [System.Text.RegularExpressions.Regex]::new(
        '(?<!\\)\$(?!\$)((?:\\.|[^$\r\n])+?)\$(?!\$)'
    )

    for ($paragraphIndex = 1; $paragraphIndex -le $Document.Paragraphs.Count; $paragraphIndex++) {
        $paragraph = $Document.Paragraphs.Item($paragraphIndex)
        try {
            $paragraphText = [string]$paragraph.Range.Text
            $hasLegacyEquationSequence = $false
            $nativeNumberInfo = Get-NativeMathTypeNumberInfo -Paragraph $paragraph
            $nativeNumberPosition = if ($null -ne $nativeNumberInfo) { $nativeNumberInfo.Position } else { $null }
            $equationNumber = $null
            if ($null -ne $nativeNumberInfo) {
                $equationNumber = $nativeNumberInfo.Number
            }

            for ($fieldIndex = 1; $fieldIndex -le $paragraph.Range.Fields.Count; $fieldIndex++) {
                $field = $null
                $fieldResult = $null
                try {
                    $field = $paragraph.Range.Fields.Item($fieldIndex)
                    $fieldCode = [string]$field.Code.Text

                    if ($fieldCode -match '(?i)\bSEQ\s+Equation\b') {
                        $hasLegacyEquationSequence = $true
                        $fieldResult = $field.Result
                        $equationNumber = ([string]$fieldResult.Text).Trim()
                    }
                }
                finally {
                    if ($null -ne $fieldResult) {
                        [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($fieldResult)
                    }
                    if ($null -ne $field) {
                        [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($field)
                    }
                }
            }

            $matches = [System.Collections.Generic.List[object]]::new()
            foreach ($match in $displayRegex.Matches($paragraphText)) {
                $type = 'display'
                $side = $null
                $numbering = $null

                if ($null -ne $nativeNumberPosition) {
                    $formulaSearchRange = $paragraph.Range.Duplicate
                    $formulaFind = $null
                    try {
                        $formulaFind = $formulaSearchRange.Find
                        $formulaFind.ClearFormatting()
                        $formulaFind.Text = '\['
                        $formulaFind.Forward = $true
                        $formulaFind.Wrap = 0
                        $formulaFind.Format = $false
                        $formulaFind.MatchCase = $true
                        $formulaFind.MatchWildcards = $false
                        if ($formulaFind.Execute()) {
                            $formulaPosition = [int]$formulaSearchRange.Start
                        }
                        else {
                            $formulaPosition = $paragraph.Range.Start + $match.Index
                        }
                    }
                    finally {
                        if ($null -ne $formulaFind -and [System.Runtime.InteropServices.Marshal]::IsComObject($formulaFind)) {
                            [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($formulaFind)
                        }
                        [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($formulaSearchRange)
                    }
                    $side = if ($nativeNumberPosition -lt $formulaPosition) { 'left' } else { 'right' }
                    $type = "display-$side-numbered"
                    $numbering = 'mathtype-native'
                }
                elseif ($hasLegacyEquationSequence) {
                    $side = 'right'
                    $type = 'display-right-numbered'
                    $numbering = 'legacy-word-seq'
                }

                $matches.Add([pscustomobject]@{
                    Position = $match.Index
                    Type = $type
                    TeX = $match.Groups[1].Value.Trim()
                    Number = $equationNumber
                    Side = $side
                    Numbering = $numbering
                })
            }

            foreach ($match in $inlineRegex.Matches($paragraphText)) {
                $matches.Add([pscustomobject]@{
                    Position = $match.Index
                    Type = 'inline'
                    TeX = $match.Groups[1].Value.Trim()
                    Number = $null
                    Side = $null
                    Numbering = $null
                })
            }

            foreach ($match in ($matches | Sort-Object Position)) {
                $records.Add([pscustomobject][ordered]@{
                    index = $formulaIndex
                    paragraph = $paragraphIndex
                    type = $match.Type
                    number = $match.Number
                    side = $match.Side
                    numbering = $match.Numbering
                    tex = $match.TeX
                })
                $formulaIndex++
            }
        }
        finally {
            if ($null -ne $paragraph) {
                [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($paragraph)
            }
        }
    }

    return $records.ToArray()
}

function Get-CodexPlainText {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [object[]]$FormulaRecords
    )

    $numberedByParagraph = @{}
    foreach ($record in $FormulaRecords) {
        if ($record.numbering -eq 'mathtype-native' -and $record.side -in @('left', 'right')) {
            $numberedByParagraph[[int]$record.paragraph] = $record
        }
    }

    $lines = [System.Collections.Generic.List[string]]::new()
    for ($paragraphIndex = 1; $paragraphIndex -le $Document.Paragraphs.Count; $paragraphIndex++) {
        if ($numberedByParagraph.ContainsKey($paragraphIndex)) {
            $record = $numberedByParagraph[$paragraphIndex]
            $marker = if ($record.side -eq 'left') { '[[MT-LEFT]]' } else { '[[MT-RIGHT]]' }
            $lines.Add("$marker\[$($record.tex)\]")
            continue
        }

        $paragraph = $Document.Paragraphs.Item($paragraphIndex)
        try {
            $text = [string]$paragraph.Range.Text
            $text = $text.TrimEnd([char]13, [char]7)
            $text = [System.Text.RegularExpressions.Regex]::Replace(
                $text,
                '[\x13-\x15]',
                ''
            )
            $lines.Add($text)
        }
        finally {
            [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($paragraph)
        }
    }

    return ($lines -join [Environment]::NewLine)
}

$inputFullPath = Get-AbsolutePath -Path $InputPath
if (-not (Test-Path -LiteralPath $inputFullPath -PathType Leaf)) {
    throw "Input file does not exist: $inputFullPath"
}

if ([System.IO.Path]::GetExtension($inputFullPath).ToLowerInvariant() -ne '.docx') {
    throw "The input must be a .docx file containing MathType OLE equations."
}

$directory = [System.IO.Path]::GetDirectoryName($inputFullPath)
$baseName = [System.IO.Path]::GetFileNameWithoutExtension($inputFullPath)

if ([string]::IsNullOrWhiteSpace($OutputDocx)) {
    $OutputDocx = Join-Path $directory ($baseName + '-codex-source.docx')
}

$outputDocxFullPath = Get-AbsolutePath -Path $OutputDocx
if ([string]::IsNullOrWhiteSpace($OutputJson)) {
    $OutputJson = [System.IO.Path]::ChangeExtension($outputDocxFullPath, '.formulas.json')
}
if ([string]::IsNullOrWhiteSpace($OutputText)) {
    $OutputText = [System.IO.Path]::ChangeExtension($outputDocxFullPath, '.txt')
}

$outputJsonFullPath = Get-AbsolutePath -Path $OutputJson
$outputTextFullPath = Get-AbsolutePath -Path $OutputText

foreach ($outputPath in @($outputDocxFullPath, $outputJsonFullPath, $outputTextFullPath)) {
    if ([System.StringComparer]::OrdinalIgnoreCase.Equals($inputFullPath, $outputPath)) {
        throw "The source document is never overwritten. Choose a different output path: $outputPath"
    }

    $outputDirectory = [System.IO.Path]::GetDirectoryName($outputPath)
    if (-not (Test-Path -LiteralPath $outputDirectory -PathType Container)) {
        [void](New-Item -ItemType Directory -Path $outputDirectory -Force)
    }
}

if (-not (Test-Path 'Registry::HKEY_CLASSES_ROOT\Word.Application\CLSID')) {
    throw "Microsoft Word desktop is not installed or its COM registration is missing."
}

if (-not (Test-Path 'Registry::HKEY_CLASSES_ROOT\Equation.DSMT4\CLSID')) {
    throw "MathType 7 OLE registration (Equation.DSMT4) was not found."
}

$word = $null
$document = $null

try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = [bool]$Visible
    $word.DisplayAlerts = 0
    $document = $word.Documents.Open($inputFullPath, $false, $true, $false)
    $document.Activate()

    $mathTypeCountBefore = Get-MathTypeObjectCount -Document $document
    $preExistingMarkers = Get-FormulaMarkerCount -Text ([string]$document.Content.Text)

    if ($mathTypeCountBefore -gt 0 -and $preExistingMarkers.Total -gt 0) {
        throw "The document mixes MathType OLE objects with unconverted TeX markers. Exporting the whole document would toggle them in opposite directions, so the operation was stopped."
    }

    $document.SaveAs2($outputDocxFullPath, 16)

    if ($mathTypeCountBefore -gt 0) {
        $document.Content.Select()
        [void](Invoke-MathTypeToggle -Word $word -PreferredMacroName $MacroName)
        $document.Save()
    }

    $mathTypeCountAfter = Get-MathTypeObjectCount -Document $document
    $markerCounts = Get-FormulaMarkerCount -Text ([string]$document.Content.Text)
    $formulaRecords = @(Get-FormulaRecords -Document $document)

    if (-not $SkipVerification) {
        if ($mathTypeCountAfter -ne 0) {
            throw "Export was incomplete: $mathTypeCountAfter MathType OLE object(s) remain in the working copy."
        }

        if ($mathTypeCountBefore -ne $markerCounts.Total) {
            throw "Export verification failed: expected $mathTypeCountBefore TeX formula(s), but found $($markerCounts.Total)."
        }

        if ($formulaRecords.Count -ne $markerCounts.Total) {
            throw "Formula-map verification failed: expected $($markerCounts.Total) record(s), but produced $($formulaRecords.Count)."
        }
    }

    $document.Save()

    $manifest = [pscustomobject][ordered]@{
        source_document = $inputFullPath
        editable_docx = $outputDocxFullPath
        exported_at = [DateTime]::UtcNow.ToString('o')
        mathtype_objects = $mathTypeCountBefore
        formulas = $formulaRecords
    }

    $utf8WithBom = [System.Text.UTF8Encoding]::new($true)
    [System.IO.File]::WriteAllText(
        $outputJsonFullPath,
        ($manifest | ConvertTo-Json -Depth 8),
        $utf8WithBom
    )

    $plainText = Get-CodexPlainText `
        -Document $document `
        -FormulaRecords $formulaRecords
    [System.IO.File]::WriteAllText($outputTextFullPath, $plainText, $utf8WithBom)

    Write-Output "MathType document export completed."
    Write-Output "Source:        $inputFullPath"
    Write-Output "Editable DOCX: $outputDocxFullPath"
    Write-Output "Formula map:   $outputJsonFullPath"
    Write-Output "Plain text:    $outputTextFullPath"
    Write-Output "Exported formulas: $($formulaRecords.Count)"
}
finally {
    if ($null -ne $document) {
        try {
            $document.Saved = $true
            $document.Close()
        }
        catch {
        }
        [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($document)
    }

    if ($null -ne $word) {
        $normalTemplate = $null
        try {
            $normalTemplate = $word.NormalTemplate
            $normalTemplate.Saved = $true
        }
        catch {
        }
        finally {
            if ($null -ne $normalTemplate) {
                [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($normalTemplate)
            }
        }

        try {
            $word.Quit()
        }
        catch {
            try {
                $word.Quit(0)
            }
            catch {
            }
        }
        [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($word)
    }

    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}
