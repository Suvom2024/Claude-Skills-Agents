[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0, ParameterSetName = 'Path')]
    [string]$InputPath,

    [Parameter(Mandatory = $true, ParameterSetName = 'Text')]
    [AllowEmptyString()]
    [string]$SourceText,

    [Parameter(Position = 1)]
    [string]$OutputPath,

    [string]$MacroName = "MTCommand_TeXToggle",

    [switch]$Visible,

    [switch]$SkipVerification,

    [switch]$ManifestStdout,

    $WordApplication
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

function Release-ComObject {
    param($Value)

    if ($null -ne $Value -and [Runtime.InteropServices.Marshal]::IsComObject($Value)) {
        try { [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($Value) } catch {}
    }
}

function Get-ManifestNativeNumberField {
    param([Parameter(Mandatory = $true)]$Paragraph)

    $range = $null
    $fields = $null
    try {
        $range = $Paragraph.Range
        $fields = $range.Fields
        for ($index = 1; $index -le $fields.Count; $index++) {
            $field = $fields.Item($index)
            $code = $null
            try {
                $code = $field.Code
                if ([string]$code.Text -match '(?i)^\s*MACROBUTTON\s+MTPlaceRef\b') {
                    $code = $null
                    return $field
                }
            }
            finally {
                Release-ComObject $code
            }
            Release-ComObject $field
        }
        return $null
    }
    finally {
        Release-ComObject $fields
        Release-ComObject $range
    }
}

function Get-ManifestNativeNumberText {
    param([Parameter(Mandatory = $true)]$Paragraph)

    $outerCode = $null
    $nestedResults = @{}
    $range = $null
    $fields = $null
    try {
        $range = $Paragraph.Range
        $fields = $range.Fields
        for ($index = 1; $index -le $fields.Count; $index++) {
            $field = $null
            $codeRange = $null
            $resultRange = $null
            try {
                $field = $fields.Item($index)
                $codeRange = $field.Code
                $code = ([string]$codeRange.Text).Trim()
                if ($code -match '(?i)^MACROBUTTON\s+MTPlaceRef\b') {
                    $outerCode = $code
                    continue
                }
                if ($code -match '(?i)^SEQ\s+(?:MTEqn|MTChap|MTSec)\b') {
                    $resultRange = $field.Result
                    $normalized = [Text.RegularExpressions.Regex]::Replace($code, '\s+', ' ')
                    $nestedResults[$normalized] = [string]$resultRange.Text
                }
            }
            finally {
                Release-ComObject $resultRange
                Release-ComObject $codeRange
                Release-ComObject $field
            }
        }
    }
    finally {
        Release-ComObject $fields
        Release-ComObject $range
    }

    if ([string]::IsNullOrWhiteSpace($outerCode)) { return $null }
    $display = [Text.RegularExpressions.Regex]::Replace(
        $outerCode,
        '(?i)^\s*MACROBUTTON\s+MTPlaceRef(?:\s+\\\*\s+\w+)*\s*',
        ''
    )
    $nestedPattern = [Text.RegularExpressions.Regex]::new("\x13([^\x15]*)\x15")
    $display = $nestedPattern.Replace(
        $display,
        [Text.RegularExpressions.MatchEvaluator]{
            param($match)
            $nestedCode = [Text.RegularExpressions.Regex]::Replace($match.Groups[1].Value.Trim(), '\s+', ' ')
            if ($nestedCode -match '(?i)\\h\b') { return '' }
            if ($nestedResults.ContainsKey($nestedCode)) { return [string]$nestedResults[$nestedCode] }
            return ''
        }
    )
    return [Text.RegularExpressions.Regex]::Replace($display, '[\x13-\x15]', '').Trim()
}

function Get-ManifestParagraphIndex {
    param(
        [Parameter(Mandatory = $true)]$Document,
        [Parameter(Mandatory = $true)]$Paragraph,
        $IndexByStart
    )

    $start = [int]$Paragraph.Range.Start
    if ($null -ne $IndexByStart -and $IndexByStart.ContainsKey($start)) {
        return [int]$IndexByStart[$start]
    }
    for ($index = 1; $index -le $Document.Paragraphs.Count; $index++) {
        $candidate = $null
        try {
            $candidate = $Document.Paragraphs.Item($index)
            if ([int]$candidate.Range.Start -eq $start) { return $index }
        }
        finally { Release-ComObject $candidate }
    }
    return 0
}

function New-ParagraphIndexByStart {
    param([Parameter(Mandatory = $true)]$Document)

    $map = @{}
    for ($index = 1; $index -le $Document.Paragraphs.Count; $index++) {
        $paragraph = $null
        $range = $null
        try {
            $paragraph = $Document.Paragraphs.Item($index)
            $range = $paragraph.Range
            $map[[int]$range.Start] = $index
        }
        finally {
            Release-ComObject $range
            Release-ComObject $paragraph
        }
    }
    return $map
}

function Set-EmbeddedMathTypeManifest {
    param(
        [Parameter(Mandatory = $true)]$Document,
        [Parameter(Mandatory = $true)]$Manifest
    )

    $namespace = 'urn:mathtype-word-assistant:manifest:v1'
    $json = $Manifest | ConvertTo-Json -Depth 12 -Compress
    $payload = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($json))
    $xml = '<?xml version="1.0" encoding="UTF-8"?><manifest xmlns="' + $namespace + '" encoding="base64-utf8">' + $payload + '</manifest>'
    $allParts = $null
    $existing = $null
    $part = $null
    try {
        $allParts = $Document.CustomXMLParts
        $existing = $allParts.SelectByNamespace($namespace)
        for ($index = $existing.Count; $index -ge 1; $index--) {
            $candidate = $null
            try {
                $candidate = $existing.Item($index)
                [void]$candidate.Delete()
            }
            finally { Release-ComObject $candidate }
        }
        $part = $allParts.Add($xml)
    }
    finally {
        Release-ComObject $part
        Release-ComObject $existing
        Release-ComObject $allParts
    }
}

function Initialize-EmbeddedFormulaManifest {
    param(
        [Parameter(Mandatory = $true)]$Document,
        [Parameter(Mandatory = $true)][string]$DocumentPath
    )

    $ordered = [Collections.Generic.List[object]]::new()
    for ($index = 1; $index -le $Document.InlineShapes.Count; $index++) {
        $shape = $null
        try {
            $shape = $Document.InlineShapes.Item($index)
            try {
                if ([string]$shape.OLEFormat.ProgID -match '^Equation\.DSMT') {
                    $ordered.Add([pscustomobject]@{ Index = $index; Start = [int]$shape.Range.Start })
                }
            }
            catch {}
        }
        finally { Release-ComObject $shape }
    }

    $records = [Collections.Generic.List[object]]::new()
    $paragraphIndexByStart = New-ParagraphIndexByStart -Document $Document
    $ordinal = 0
    foreach ($item in @($ordered | Sort-Object Start)) {
        $shape = $null
        $shapeRange = $null
        $bookmarkRange = $null
        $bookmark = $null
        $paragraph = $null
        $paragraphRange = $null
        $numberField = $null
        $numberCode = $null
        try {
            $shape = $Document.InlineShapes.Item([int]$item.Index)
            $shapeRange = $shape.Range
            $ordinal++
            $id = 'eq_{0:D4}' -f $ordinal
            while ($Document.Bookmarks.Exists('MTF_' + $id)) {
                $ordinal++
                $id = 'eq_{0:D4}' -f $ordinal
            }
            $bookmarkRange = $shapeRange.Duplicate
            $bookmark = $Document.Bookmarks.Add('MTF_' + $id, $bookmarkRange)
            $paragraph = $shapeRange.Paragraphs.First
            $paragraphRange = $paragraph.Range
            $numberField = Get-ManifestNativeNumberField -Paragraph $paragraph
            $layout = 'inline'
            if ($null -ne $numberField) {
                $numberCode = $numberField.Code
                $layout = if ($numberCode.Start -lt $shapeRange.Start) { 'left-numbered' } else { 'right-numbered' }
            }
            else {
                $visibleText = [Text.RegularExpressions.Regex]::Replace([string]$paragraphRange.Text, '[\x00-\x1F\uFFFC]', '').Trim()
                if ($paragraphRange.InlineShapes.Count -eq 1 -and $visibleText.Length -eq 0) { $layout = 'display' }
            }
            $records.Add([ordered]@{
                id = $id
                index = $records.Count + 1
                paragraph = Get-ManifestParagraphIndex -Document $Document -Paragraph $paragraph -IndexByStart $paragraphIndexByStart
                layout = $layout
                number = if ($null -ne $numberField) { Get-ManifestNativeNumberText -Paragraph $paragraph } else { $null }
                reference_count = 0
                prog_id = [string]$shape.OLEFormat.ProgID
            })
        }
        finally {
            Release-ComObject $numberCode
            Release-ComObject $numberField
            Release-ComObject $paragraphRange
            Release-ComObject $paragraph
            Release-ComObject $bookmark
            Release-ComObject $bookmarkRange
            Release-ComObject $shapeRange
            Release-ComObject $shape
        }
    }

    $manifest = [ordered]@{
        schema = 'mathtype-word-assistant-manifest/v2'
        document = $DocumentPath
        generated_at = [DateTime]::Now.ToString('o')
        managed_revision = 0
        formula_count = $records.Count
        reference_count = 0
        formulas = @($records)
        references = @()
    }
    Set-EmbeddedMathTypeManifest -Document $Document -Manifest $manifest
    return $manifest
}

function Get-MathTypeObjectCount {
    param(
        [Parameter(Mandatory = $true)]
        $Document
    )

    $count = 0

    for ($index = 1; $index -le $Document.InlineShapes.Count; $index++) {
        $shape = $Document.InlineShapes.Item($index)
        try {
            $progId = [string]$shape.OLEFormat.ProgID
            if ($progId -match '^Equation\.DSMT') {
                $count++
            }
        }
        catch {
            # Non-OLE inline shapes do not expose OLEFormat.ProgID.
        }
        finally {
            if ($null -ne $shape) {
                [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($shape)
            }
        }
    }

    for ($index = 1; $index -le $Document.Shapes.Count; $index++) {
        $shape = $Document.Shapes.Item($index)
        try {
            $progId = [string]$shape.OLEFormat.ProgID
            if ($progId -match '^Equation\.DSMT') {
                $count++
            }
        }
        catch {
            # Most floating shapes are not OLE objects.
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

    # MathType Toggle TeX recognizes $...$ as inline math and \[...\] as
    # display math. The inline expression is intentionally limited to one
    # paragraph so ordinary dollar signs are less likely to be misidentified.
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

function Get-NumberMarkerCounts {
    param(
        [AllowEmptyString()]
        [string]$Text
    )

    $right = [System.Text.RegularExpressions.Regex]::Matches(
        $Text,
        '\[\[MT-RIGHT\]\]',
        [System.Text.RegularExpressions.RegexOptions]::IgnoreCase
    ).Count

    $left = [System.Text.RegularExpressions.Regex]::Matches(
        $Text,
        '\[\[MT-LEFT\]\]',
        [System.Text.RegularExpressions.RegexOptions]::IgnoreCase
    ).Count

    return [pscustomobject]@{
        Right = $right
        Left = $left
        Total = $right + $left
    }
}

function Get-MathTypeInlineShapeCount {
    param(
        [Parameter(Mandatory = $true)]
        $Range
    )

    $count = 0
    for ($index = 1; $index -le $Range.InlineShapes.Count; $index++) {
        $shape = $null
        try {
            $shape = $Range.InlineShapes.Item($index)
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

function Prepare-NumberedEquations {
    param(
        [Parameter(Mandatory = $true)]
        $Document
    )

    $records = [System.Collections.Generic.List[object]]::new()
    $bookmarkIndex = 1

    for ($paragraphIndex = 1; $paragraphIndex -le $Document.Paragraphs.Count; $paragraphIndex++) {
        $paragraph = $Document.Paragraphs.Item($paragraphIndex)
        $markerRange = $null
        try {
            $paragraphText = [string]$paragraph.Range.Text
            $paragraphMarkers = Get-FormulaMarkerCount -Text $paragraphText
            $numberMarkers = Get-NumberMarkerCounts -Text $paragraphText

            if ($numberMarkers.Total -eq 0) {
                continue
            }

            $remainingText = [System.Text.RegularExpressions.Regex]::Replace(
                $paragraphText,
                '\[\[MT-(?:RIGHT|LEFT)\]\]',
                '',
                [System.Text.RegularExpressions.RegexOptions]::IgnoreCase
            )
            $remainingText = [System.Text.RegularExpressions.Regex]::Replace(
                $remainingText,
                '\\\[(?s:.*?)\\\]',
                ''
            )
            $remainingText = [System.Text.RegularExpressions.Regex]::Replace(
                $remainingText,
                '[\x00-\x20\u00A0]',
                ''
            )

            if (
                $paragraphMarkers.Display -ne 1 -or
                $paragraphMarkers.Inline -ne 0 -or
                $numberMarkers.Total -ne 1 -or
                $remainingText.Length -ne 0
            ) {
                throw "Use exactly one [[MT-RIGHT]] or [[MT-LEFT]] marker immediately before one \\[...\\] formula in a paragraph containing no other visible text."
            }

            $side = if ($numberMarkers.Right -eq 1) { 'Right' } else { 'Left' }
            $marker = if ($side -eq 'Right') { '[[MT-RIGHT]]' } else { '[[MT-LEFT]]' }
            $markerRange = $paragraph.Range.Duplicate
            $find = $markerRange.Find
            $find.ClearFormatting()
            $find.Text = $marker
            $find.Forward = $true
            $find.Wrap = 0
            $find.Format = $false
            $find.MatchCase = $false
            $find.MatchWildcards = $false

            if (-not $find.Execute()) {
                throw "Could not locate the validated $marker marker in paragraph $paragraphIndex."
            }

            $markerRange.Text = ''
            $bookmarkRange = $paragraph.Range.Duplicate
            $bookmarkName = 'MTNum{0}{1:D4}' -f $side.Substring(0, 1), $bookmarkIndex
            $bookmark = $Document.Bookmarks.Add($bookmarkName, $bookmarkRange)
            $records.Add([pscustomobject]@{
                BookmarkName = $bookmarkName
                Side = $side
                Paragraph = $paragraphIndex
            })
            $bookmarkIndex++

            foreach ($comObject in @($find, $bookmarkRange, $bookmark)) {
                if ($null -ne $comObject -and [System.Runtime.InteropServices.Marshal]::IsComObject($comObject)) {
                    [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($comObject)
                }
            }
        }
        finally {
            if ($null -ne $paragraph) {
                [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($paragraph)
            }
            if ($null -ne $markerRange) {
                [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($markerRange)
            }
        }
    }

    return $records.ToArray()
}

function Invoke-MathTypeMacro {
    param(
        [Parameter(Mandatory = $true)]
        $Word,

        [Parameter(Mandatory = $true)]
        [string]$MacroName,

        [string]$ModuleName = 'UILib'
    )

    $macroCandidates = @(
        $MacroName,
        "MathTypeCommands.$ModuleName.$MacroName"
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

    throw ("MathType macro '$MacroName' could not be executed. Attempts: " + ($errors -join ' | '))
}

function Test-MathTypeNumberingInitialized {
    param(
        [Parameter(Mandatory = $true)]
        $Document
    )

    for ($index = 1; $index -le $Document.Fields.Count; $index++) {
        $field = $null
        try {
            $field = $Document.Fields.Item($index)
            $code = [string]$field.Code.Text
            if ($code -match '(?i)\bMTEditEquationSection\d*\b|\bSEQ\s+MTSec\b|\bSEQ\s+MTChap\b') {
                return $true
            }
        }
        finally {
            if ($null -ne $field) {
                [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($field)
            }
        }
    }

    return $false
}

function Get-MathTypeNativeNumberCount {
    param(
        [Parameter(Mandatory = $true)]
        $Document
    )

    $count = 0
    for ($index = 1; $index -le $Document.Fields.Count; $index++) {
        $field = $null
        try {
            $field = $Document.Fields.Item($index)
            if ([string]$field.Code.Text -match '(?i)\bMACROBUTTON\s+MTPlaceRef\b') {
                $count++
            }
        }
        finally {
            if ($null -ne $field) {
                [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($field)
            }
        }
    }

    return $count
}

function Initialize-MathTypeNumbering {
    param(
        [Parameter(Mandatory = $true)]
        $Word,

        [Parameter(Mandatory = $true)]
        $Document
    )

    if (Test-MathTypeNumberingInitialized -Document $Document) {
        return $false
    }

    $startRange = $Document.Range($Document.Content.Start, $Document.Content.Start)
    try {
        $startRange.Select()
        [void](Invoke-MathTypeMacro -Word $Word -MacroName 'MTCommand_InsertNextChapter')
    }
    finally {
        [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($startRange)
    }

    if (-not (Test-MathTypeNumberingInitialized -Document $Document)) {
        throw "MathType did not create its native chapter/section numbering fields."
    }

    return $true
}

function Apply-MathTypeDisplayStyle {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        $Paragraph
    )

    $paragraphRange = $Paragraph.Range
    $displayStyle = $null
    $pageSetup = $null
    $section = $null
    $baseStyle = $null
    $normalStyle = $null
    $paragraphFormat = $null

    try {
        # Mirrors MathType's MTInsertEquation.CreateDisplayEquationStyle VBA:
        # the native style is based on the current paragraph and owns the
        # centered/right tab stops used by both left and right numbering.
        try {
            $displayStyle = $Document.Styles.Item('MTDisplayEquation')
        }
        catch {
            $displayStyle = $Document.Styles.Add('MTDisplayEquation', 1)
            $baseStyle = $paragraphRange.Style
            $displayStyle.BaseStyle = $baseStyle
            $displayStyle.ParagraphFormat.TabStops.ClearAll()

            $section = $paragraphRange.Sections.Item(1)
            $pageSetup = $section.PageSetup
            $documentWidth = [single](
                $pageSetup.PageWidth - $pageSetup.LeftMargin - $pageSetup.RightMargin
            )
            $indent = [single]$paragraphRange.ParagraphFormat.LeftIndent
            [void]$displayStyle.ParagraphFormat.TabStops.Add(
                ($indent + (($documentWidth - $indent) / 2)), 1, 0
            )
            [void]$displayStyle.ParagraphFormat.TabStops.Add($documentWidth, 2, 0)
            $normalStyle = $Document.Styles.Item(-1)
            $displayStyle.NextParagraphStyle = $normalStyle
        }

        $paragraphRange.Style = $displayStyle

        # Existing documents or user machines can already have an
        # MTDisplayEquation style with different tab stops. Apply the V2
        # center/right stops directly to every numbered paragraph so layout is
        # independent of local Word/MathType defaults.
        if ($null -eq $section) {
            $section = $paragraphRange.Sections.Item(1)
        }
        if ($null -eq $pageSetup) {
            $pageSetup = $section.PageSetup
        }
        $documentWidth = [single](
            $pageSetup.PageWidth - $pageSetup.LeftMargin - $pageSetup.RightMargin
        )
        $paragraphFormat = $paragraphRange.ParagraphFormat
        $indent = [single]$paragraphFormat.LeftIndent
        $paragraphFormat.TabStops.ClearAll()
        [void]$paragraphFormat.TabStops.Add(
            ($indent + (($documentWidth - $indent) / 2)), 1, 0
        )
        [void]$paragraphFormat.TabStops.Add($documentWidth, 2, 0)
    }
    finally {
        foreach ($comObject in @($paragraphFormat, $normalStyle, $baseStyle, $pageSetup, $section, $displayStyle, $paragraphRange)) {
            if ($null -ne $comObject -and [System.Runtime.InteropServices.Marshal]::IsComObject($comObject)) {
                [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($comObject)
            }
        }
    }
}

function Format-NativeNumberedEquations {
    param(
        [Parameter(Mandatory = $true)]
        $Word,

        [Parameter(Mandatory = $true)]
        $Document,

        [object[]]$Records
    )

    $rightCount = 0
    $leftCount = 0
    $nativeNumberCountBefore = Get-MathTypeNativeNumberCount -Document $Document

    foreach ($record in $Records) {
        $bookmarkName = [string]$record.BookmarkName
        if (-not $Document.Bookmarks.Exists($bookmarkName)) {
            throw "The temporary bookmark '$bookmarkName' was lost during MathType conversion."
        }

        $bookmark = $Document.Bookmarks.Item($bookmarkName)
        $paragraph = $bookmark.Range.Paragraphs.First
        $paragraphRange = $paragraph.Range
        $shape = $null
        $numberRange = $null

        try {
            $mathTypeCount = Get-MathTypeInlineShapeCount -Range $paragraphRange
            $visibleText = [System.Text.RegularExpressions.Regex]::Replace(
                [string]$paragraphRange.Text,
                '[\x00-\x1F\uFFFC]',
                ''
            ).Trim()

            if ($mathTypeCount -ne 1 -or $visibleText.Length -ne 0) {
                throw "Numbered equation '$bookmarkName' did not convert to exactly one standalone MathType object. Detected objects: $mathTypeCount; remaining text: '$visibleText'."
            }

            Apply-MathTypeDisplayStyle -Document $Document -Paragraph $paragraph
            $shape = $paragraph.Range.InlineShapes.Item(1)
            if ([string]$record.Side -eq 'Right') {
                # Toggle TeX already leaves the leading tab required by
                # MTDisplayEquation. Only add the tab between the formula
                # and the native right-side number here.
                $numberRange = $Document.Range($shape.Range.End, $shape.Range.End)
                $numberRange.Text = "`t"
                $numberRange.Collapse(0)
                $numberRange.Select()
                [void](Invoke-MathTypeMacro -Word $Word -MacroName 'MTCommand_InsertEqnNum')
                Apply-MathTypeDisplayStyle -Document $Document -Paragraph $paragraph
                $rightCount++
            }
            else {
                $numberRange = $Document.Range($shape.Range.Start, $shape.Range.Start)
                $numberRange.Select()
                [void](Invoke-MathTypeMacro -Word $Word -MacroName 'MTCommand_InsertEqnNum')
                $Word.Selection.TypeText("`t")
                Apply-MathTypeDisplayStyle -Document $Document -Paragraph $paragraph
                $leftCount++
            }

            $insertedNumberField = Get-ManifestNativeNumberField -Paragraph $paragraph
            if ($null -eq $insertedNumberField) {
                throw "MathType did not insert a native equation number for '$bookmarkName'."
            }
            Release-ComObject $insertedNumberField

            $bookmark.Delete()
        }
        finally {
            foreach ($comObject in @($shape, $numberRange, $paragraphRange, $paragraph, $bookmark)) {
                if ($null -ne $comObject -and [System.Runtime.InteropServices.Marshal]::IsComObject($comObject)) {
                    [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($comObject)
                }
            }
        }
    }

    [void]$Document.Fields.Update()
    $nativeNumberCountAfter = Get-MathTypeNativeNumberCount -Document $Document
    if ($nativeNumberCountAfter -ne ($nativeNumberCountBefore + $Records.Count)) {
        throw "MathType native numbering verification failed: expected $($Records.Count) new number(s), found $($nativeNumberCountAfter - $nativeNumberCountBefore)."
    }
    return [pscustomobject]@{
        Right = $rightCount
        Left = $leftCount
        Total = $rightCount + $leftCount
    }
}

function Format-MathTypeParagraphs {
    param(
        [Parameter(Mandatory = $true)]
        $Document
    )

    $centeredCount = 0

    for ($paragraphIndex = 1; $paragraphIndex -le $Document.Paragraphs.Count; $paragraphIndex++) {
        $paragraph = $Document.Paragraphs.Item($paragraphIndex)
        $mathTypeObjectsInParagraph = 0
        $hasNativeMathTypeNumber = $false

        try {
            for ($shapeIndex = 1; $shapeIndex -le $paragraph.Range.InlineShapes.Count; $shapeIndex++) {
                $inlineShape = $paragraph.Range.InlineShapes.Item($shapeIndex)
                try {
                    $progId = [string]$inlineShape.OLEFormat.ProgID
                    if ($progId -match '^Equation\.DSMT') {
                        $mathTypeObjectsInParagraph++
                    }
                }
                catch {
                }
                finally {
                    if ($null -ne $inlineShape) {
                        [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($inlineShape)
                    }
                }
            }

            for ($fieldIndex = 1; $fieldIndex -le $paragraph.Range.Fields.Count; $fieldIndex++) {
                $field = $null
                try {
                    $field = $paragraph.Range.Fields.Item($fieldIndex)
                    if ([string]$field.Code.Text -match '(?i)\bMACROBUTTON\s+MTPlaceRef\b') {
                        $hasNativeMathTypeNumber = $true
                        break
                    }
                }
                finally {
                    if ($null -ne $field) {
                        [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($field)
                    }
                }
            }

            # A display equation occupies a paragraph whose only visible
            # content is one or more OLE replacement characters. Inline
            # equations retain surrounding text and are left untouched.
            $paragraphText = [string]$paragraph.Range.Text
            $visibleText = [System.Text.RegularExpressions.Regex]::Replace(
                $paragraphText,
                '[\x00-\x1F\uFFFC]',
                ''
            ).Trim()

            if (
                $mathTypeObjectsInParagraph -gt 0 -and
                $visibleText.Length -eq 0 -and
                -not $hasNativeMathTypeNumber
            ) {
                # 1 = wdAlignParagraphCenter. Values are used directly so the
                # script does not require the Word primary interop assembly.
                $paragraph.Range.ParagraphFormat.Alignment = 1
                $paragraph.Range.ParagraphFormat.SpaceBefore = 6
                $paragraph.Range.ParagraphFormat.SpaceAfter = 6
                $centeredCount++
            }
        }
        finally {
            if ($null -ne $paragraph) {
                [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($paragraph)
            }
        }
    }

    return $centeredCount
}

$inputFullPath = $null
$inputExtension = '.txt'
$inputLabel = '<memory>'
if ($PSCmdlet.ParameterSetName -eq 'Path') {
    $inputFullPath = Get-AbsolutePath -Path $InputPath
    if (-not (Test-Path -LiteralPath $inputFullPath -PathType Leaf)) {
        throw "Input file does not exist: $inputFullPath"
    }

    $inputExtension = [System.IO.Path]::GetExtension($inputFullPath).ToLowerInvariant()
    if ($inputExtension -notin @('.docx', '.txt', '.md')) {
        throw "Unsupported input type '$inputExtension'. Use .docx, .txt, or .md."
    }
    $inputLabel = $inputFullPath
}

if ([string]::IsNullOrWhiteSpace($OutputPath)) {
    if ($PSCmdlet.ParameterSetName -eq 'Text') {
        $OutputPath = Join-Path (Get-Location) 'mathtype-document.docx'
    }
    else {
        $directory = [System.IO.Path]::GetDirectoryName($inputFullPath)
        $baseName = [System.IO.Path]::GetFileNameWithoutExtension($inputFullPath)
        $OutputPath = Join-Path $directory ($baseName + '-mathtype.docx')
    }
}

$outputFullPath = Get-AbsolutePath -Path $OutputPath
if ($null -ne $inputFullPath -and [System.StringComparer]::OrdinalIgnoreCase.Equals($inputFullPath, $outputFullPath)) {
    throw "Input and output paths must be different. The script never overwrites the source document."
}

$outputDirectory = [System.IO.Path]::GetDirectoryName($outputFullPath)
if (-not (Test-Path -LiteralPath $outputDirectory -PathType Container)) {
    [void](New-Item -ItemType Directory -Path $outputDirectory -Force)
}

if (-not (Test-Path 'Registry::HKEY_CLASSES_ROOT\Word.Application\CLSID')) {
    throw "Microsoft Word desktop is not installed or its COM registration is missing."
}

if (-not (Test-Path 'Registry::HKEY_CLASSES_ROOT\Equation.DSMT4\CLSID')) {
    throw "MathType 7 OLE registration (Equation.DSMT4) was not found. Install and activate MathType 7 first."
}

$word = $null
$document = $null
$ownsWordApplication = $null -eq $WordApplication

try {
    $word = if ($ownsWordApplication) { New-Object -ComObject Word.Application } else { $WordApplication }
    $word.Visible = [bool]$Visible
    $word.DisplayAlerts = 0

    if ($PSCmdlet.ParameterSetName -eq 'Path' -and $inputExtension -eq '.docx') {
        $document = $word.Documents.Open($inputFullPath, $false, $true, $false)
    }
    else {
        $document = $word.Documents.Add()
        $documentText = if ($PSCmdlet.ParameterSetName -eq 'Text') { $SourceText } else { [System.IO.File]::ReadAllText($inputFullPath) }
        $documentText = $documentText -replace "`r?`n", "`r"
        $document.Content.Text = $documentText
    }

    $document.Activate()

    $existingMathTypeCount = Get-MathTypeObjectCount -Document $document
    if ($existingMathTypeCount -gt 0) {
        throw "The source already contains $existingMathTypeCount MathType object(s). Whole-document Toggle TeX would convert them back to text, so conversion was stopped."
    }

    $markerCounts = Get-FormulaMarkerCount -Text ([string]$document.Content.Text)
    $numberMarkerCounts = Get-NumberMarkerCounts -Text ([string]$document.Content.Text)

    if ($numberMarkerCounts.Total -gt $markerCounts.Display) {
        throw "Found $($numberMarkerCounts.Total) numbered-equation marker(s), but only $($markerCounts.Display) display formula marker(s). Use [[MT-RIGHT]] or [[MT-LEFT]] immediately before a \\[...\\] formula on its own paragraph."
    }

    if ($numberMarkerCounts.Total -gt 0) {
        $numberedEquationRecords = @(
            Prepare-NumberedEquations -Document $document
        )
    }
    else {
        $numberedEquationRecords = @()
    }

    # Save a new DOCX before conversion so the source is never modified.
    # 16 is Word's wdFormatDocumentDefault (.docx) value.
    $document.SaveAs2($outputFullPath, 16)

    if ($markerCounts.Total -gt 0) {
        $document.Content.Select()
        [void](Invoke-MathTypeMacro -Word $word -MacroName $MacroName)

        if ($numberMarkerCounts.Total -gt 0) {
            $numberingWasInitialized = Initialize-MathTypeNumbering `
                -Word $word `
                -Document $document
            $numberedCounts = Format-NativeNumberedEquations `
                -Word $word `
                -Document $document `
                -Records $numberedEquationRecords
        }
        else {
            $numberingWasInitialized = $false
            $numberedCounts = [pscustomobject]@{ Right = 0; Left = 0; Total = 0 }
        }

        $centeredDisplayCount = Format-MathTypeParagraphs -Document $document
    }
    else {
        $numberingWasInitialized = $false
        $numberedCounts = [pscustomobject]@{ Right = 0; Left = 0; Total = 0 }
        $centeredDisplayCount = 0
    }

    $mathTypeCount = Get-MathTypeObjectCount -Document $document
    $remainingMarkers = Get-FormulaMarkerCount -Text ([string]$document.Content.Text)

    if (-not $SkipVerification) {
        if ($remainingMarkers.Total -ne 0) {
            throw "Conversion was incomplete: $($remainingMarkers.Total) TeX marker(s) remain in the output document."
        }

        if ($mathTypeCount -ne $markerCounts.Total) {
            throw "Verification failed: expected $($markerCounts.Total) MathType object(s), but found $mathTypeCount. The partially converted file was kept for inspection: $outputFullPath"
        }

        if ($numberedCounts.Right -ne $numberMarkerCounts.Right) {
            throw "Verification failed: expected $($numberMarkerCounts.Right) right-numbered equation(s), but created $($numberedCounts.Right)."
        }

        if ($numberedCounts.Left -ne $numberMarkerCounts.Left) {
            throw "Verification failed: expected $($numberMarkerCounts.Left) left-numbered equation(s), but created $($numberedCounts.Left)."
        }

        $remainingNumberMarkers = Get-NumberMarkerCounts -Text ([string]$document.Content.Text)
        if ($remainingNumberMarkers.Total -ne 0) {
            throw "Conversion was incomplete: one or more [[MT-RIGHT]]/[[MT-LEFT]] markers remain in the output document."
        }
    }

    $manifest = Initialize-EmbeddedFormulaManifest -Document $document -DocumentPath $outputFullPath
    $document.Save()

    if ($ManifestStdout) {
        $manifest | ConvertTo-Json -Depth 12 -Compress
    }
    else {
        Write-Output "MathType conversion completed."
        Write-Output "Input:   $inputLabel"
        Write-Output "Output:  $outputFullPath"
        Write-Output "Inline formulas:  $($markerCounts.Inline)"
        Write-Output "Display formulas: $($markerCounts.Display)"
        Write-Output "Centered display paragraphs: $centeredDisplayCount"
        Write-Output "Native right-numbered formulas: $($numberedCounts.Right)"
        Write-Output "Native left-numbered formulas:  $($numberedCounts.Left)"
        Write-Output "Native numbering initialized: $numberingWasInitialized"
        Write-Output "MathType objects: $mathTypeCount"
    }
}
finally {
    if ($null -ne $document) {
        try {
            # Mark the document as saved before closing so Word never prompts
            # during error cleanup. Calling Close() without positional COM
            # arguments works across more Word/PowerShell combinations.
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
            # MathType may touch the global template while loading commands.
            # Prevent Word from asking whether Normal.dotm should be saved.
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

        if ($ownsWordApplication) {
            try {
                $word.Quit()
            }
            catch {
                try { $word.Quit(0) } catch {}
            }
            [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($word)
        }
    }

    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}
