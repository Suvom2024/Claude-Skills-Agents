[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [string]$InputPath,

    [Parameter(Position = 1)]
    [string]$OutputPath,

    [string]$OperationsJson,

    [string]$TracePath,

    [switch]$WorkingCopy,

    [switch]$RestartWorkingCopy,

    [switch]$InventoryOnly,

    [switch]$Visible,

    [switch]$SkipVerification,

    [switch]$ManifestStdout,

    $WordApplication
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$script:TraceFullPath = $null

function Write-EditTrace {
    param([Parameter(Mandatory = $true)][string]$Message)

    if (-not [string]::IsNullOrWhiteSpace($script:TraceFullPath)) {
        Add-Content -LiteralPath $script:TraceFullPath -Value ("{0:o} {1}" -f [DateTime]::Now, $Message) -Encoding UTF8
    }
}

function Get-AbsolutePath {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path
    )

    if ([IO.Path]::IsPathRooted($Path)) {
        return [IO.Path]::GetFullPath($Path)
    }

    return [IO.Path]::GetFullPath((Join-Path (Get-Location) $Path))
}

function Publish-CompletedFile {
    param(
        [Parameter(Mandatory = $true)]
        [string]$TemporaryPath,

        [Parameter(Mandatory = $true)]
        [string]$DestinationPath
    )

    if (-not (Test-Path -LiteralPath $TemporaryPath -PathType Leaf)) {
        throw "Completed temporary file is missing: $TemporaryPath"
    }

    if (Test-Path -LiteralPath $DestinationPath -PathType Leaf) {
        $replaceBackup = $DestinationPath + '.replace-backup-' + [Guid]::NewGuid().ToString('N')
        try {
            [IO.File]::Replace($TemporaryPath, $DestinationPath, $replaceBackup, $true)
        }
        finally {
            if (Test-Path -LiteralPath $replaceBackup -PathType Leaf) {
                [IO.File]::Delete($replaceBackup)
            }
        }
    }
    else {
        [IO.File]::Move($TemporaryPath, $DestinationPath)
    }
}

function Release-ComObject {
    param($Value)

    if ($null -ne $Value -and [Runtime.InteropServices.Marshal]::IsComObject($Value)) {
        try {
            [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($Value)
        }
        catch {
        }
    }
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

function Get-EmbeddedMathTypeManifest {
    param([Parameter(Mandatory = $true)]$Document)

    $namespace = 'urn:mathtype-word-assistant:manifest:v1'
    $allParts = $null
    $matchingParts = $null
    $part = $null
    try {
        $allParts = $Document.CustomXMLParts
        $matchingParts = $allParts.SelectByNamespace($namespace)
        if ($matchingParts.Count -lt 1) { return $null }

        $part = $matchingParts.Item(1)
        [xml]$xml = [string]$part.XML
        if ($xml.DocumentElement.LocalName -ne 'manifest' -or
            $xml.DocumentElement.NamespaceURI -ne $namespace -or
            $xml.DocumentElement.GetAttribute('encoding') -ne 'base64-utf8') {
            return $null
        }

        $json = [Text.Encoding]::UTF8.GetString(
            [Convert]::FromBase64String($xml.DocumentElement.InnerText.Trim())
        )
        return ($json | ConvertFrom-Json)
    }
    catch {
        return $null
    }
    finally {
        Release-ComObject $part
        Release-ComObject $matchingParts
        Release-ComObject $allParts
    }
}

function Test-MathTypeInlineShape {
    param(
        [Parameter(Mandatory = $true)]
        $Shape
    )

    try {
        return ([string]$Shape.OLEFormat.ProgID -match '^Equation\.DSMT')
    }
    catch {
        return $false
    }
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
            if (Test-MathTypeInlineShape -Shape $shape) {
                $count++
            }
        }
        finally {
            Release-ComObject $shape
        }
    }

    for ($index = 1; $index -le $Document.Shapes.Count; $index++) {
        $shape = $null
        try {
            $shape = $Document.Shapes.Item($index)
            try {
                if ([string]$shape.OLEFormat.ProgID -match '^Equation\.DSMT') {
                    $count++
                }
            }
            catch {
            }
        }
        finally {
            Release-ComObject $shape
        }
    }

    return $count
}

function Invoke-MathTypeMacro {
    param(
        [Parameter(Mandatory = $true)]
        $Word,

        [Parameter(Mandatory = $true)]
        [string[]]$Candidates
    )

    $errors = [Collections.Generic.List[string]]::new()
    foreach ($candidate in ($Candidates | Select-Object -Unique)) {
        try {
            [void]$Word.Run($candidate)
            return $candidate
        }
        catch {
            $errors.Add("$candidate -> $($_.Exception.Message)")
        }
    }

    throw ('MathType macro could not be executed. Attempts: ' + ($errors -join ' | '))
}

function Invoke-MathTypeToggle {
    param(
        [Parameter(Mandatory = $true)]
        $Word
    )

    return Invoke-MathTypeMacro -Word $Word -Candidates @(
        'MTCommand_TeXToggle',
        'MathTypeCommands.UILib.MTCommand_TeXToggle'
    )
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
            Release-ComObject $field
        }
    }

    return $false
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
        $Document.Activate()
        $startRange.Select()
        [void](Invoke-MathTypeMacro -Word $Word -Candidates @(
            'MTCommand_InsertNextChapter',
            'MathTypeCommands.UILib.MTCommand_InsertNextChapter'
        ))
    }
    finally {
        Release-ComObject $startRange
    }

    if (-not (Test-MathTypeNumberingInitialized -Document $Document)) {
        throw 'MathType did not create its native chapter/section fields.'
    }

    return $true
}

function Get-NativeNumberField {
    param(
        [Parameter(Mandatory = $true)]
        $Paragraph
    )

    for ($index = 1; $index -le $Paragraph.Range.Fields.Count; $index++) {
        $field = $Paragraph.Range.Fields.Item($index)
        if ([string]$field.Code.Text -match '(?i)^\s*MACROBUTTON\s+MTPlaceRef\b') {
            return $field
        }
        Release-ComObject $field
    }

    return $null
}

function Get-NativeNumberDisplayText {
    param(
        [Parameter(Mandatory = $true)]
        $Paragraph
    )

    $outerCode = $null
    $nestedResults = @{}

    for ($index = 1; $index -le $Paragraph.Range.Fields.Count; $index++) {
        $field = $null
        $codeRange = $null
        $resultRange = $null
        try {
            $field = $Paragraph.Range.Fields.Item($index)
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

    if ([string]::IsNullOrWhiteSpace($outerCode)) {
        return $null
    }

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
            $nestedCode = [Text.RegularExpressions.Regex]::Replace(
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

    return [Text.RegularExpressions.Regex]::Replace($display, '[\x13-\x15]', '').Trim()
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
    $baseStyle = $null
    $normalStyle = $null
    $section = $null
    $pageSetup = $null
    $paragraphFormat = $null

    try {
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
            $width = [single](
                $pageSetup.PageWidth - $pageSetup.LeftMargin - $pageSetup.RightMargin
            )
            $indent = [single]$paragraphRange.ParagraphFormat.LeftIndent
            [void]$displayStyle.ParagraphFormat.TabStops.Add(
                ($indent + (($width - $indent) / 2)),
                1,
                0
            )
            [void]$displayStyle.ParagraphFormat.TabStops.Add($width, 2, 0)
            $normalStyle = $Document.Styles.Item(-1)
            $displayStyle.NextParagraphStyle = $normalStyle
        }

        $paragraphRange.Style = $displayStyle

        # New paragraphs can inherit direct tab formatting from their anchor,
        # which overrides the MTDisplayEquation style. Set the V2 center/right
        # tab stops directly on every numbered paragraph as well.
        if ($null -eq $section) {
            $section = $paragraphRange.Sections.Item(1)
        }
        if ($null -eq $pageSetup) {
            $pageSetup = $section.PageSetup
        }
        $width = [single](
            $pageSetup.PageWidth - $pageSetup.LeftMargin - $pageSetup.RightMargin
        )
        $paragraphFormat = $paragraphRange.ParagraphFormat
        $indent = [single]$paragraphFormat.LeftIndent
        $paragraphFormat.TabStops.ClearAll()
        [void]$paragraphFormat.TabStops.Add(
            ($indent + (($width - $indent) / 2)),
            1,
            0
        )
        [void]$paragraphFormat.TabStops.Add($width, 2, 0)
    }
    finally {
        Release-ComObject $paragraphFormat
        Release-ComObject $pageSetup
        Release-ComObject $section
        Release-ComObject $normalStyle
        Release-ComObject $baseStyle
        Release-ComObject $displayStyle
        Release-ComObject $paragraphRange
    }
}

function Add-NativeNumberToParagraph {
    param(
        [Parameter(Mandatory = $true)]
        $Word,

        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        $Paragraph,

        [Parameter(Mandatory = $true)]
        [ValidateSet('right-numbered', 'left-numbered')]
        [string]$Layout
    )

    [void](Initialize-MathTypeNumbering -Word $Word -Document $Document)
    Apply-MathTypeDisplayStyle -Document $Document -Paragraph $Paragraph

    $shape = $null
    $numberRange = $null
    try {
        for ($index = 1; $index -le $Paragraph.Range.InlineShapes.Count; $index++) {
            $candidate = $Paragraph.Range.InlineShapes.Item($index)
            if (Test-MathTypeInlineShape -Shape $candidate) {
                $shape = $candidate
                break
            }
            Release-ComObject $candidate
        }

        if ($null -eq $shape) {
            throw 'Numbered paragraph does not contain a MathType OLE formula.'
        }

        if ($Layout -eq 'right-numbered') {
            # The caller has already inserted the one positioning tab before
            # the OLE. Add only the tab between the formula and right number.
            $numberRange = $Document.Range($shape.Range.End, $shape.Range.End)
            $numberRange.Text = "`t"
            $numberRange.Collapse(0)
            $Document.Activate()
            $numberRange.Select()
        }
        else {
            $numberRange = $Document.Range($shape.Range.Start, $shape.Range.Start)
            $Document.Activate()
            $numberRange.Select()
        }

        [void](Invoke-MathTypeMacro -Word $Word -Candidates @(
            'MTCommand_InsertEqnNum',
            'MathTypeCommands.UILib.MTCommand_InsertEqnNum'
        ))

        if ($Layout -eq 'left-numbered') {
            $Word.Selection.TypeText("`t")
        }
    }
    finally {
        Release-ComObject $numberRange
        Release-ComObject $shape
    }

    $nativeField = Get-NativeNumberField -Paragraph $Paragraph
    if ($null -eq $nativeField) {
        throw 'MathType did not create a native MTPlaceRef equation number.'
    }
    Release-ComObject $nativeField
}

function Test-FormulaId {
    param([string]$Id)

    return (
        -not [string]::IsNullOrWhiteSpace($Id) -and
        $Id -match '^[A-Za-z][A-Za-z0-9_]{0,27}$'
    )
}

function Get-FormulaBookmarkName {
    param([Parameter(Mandatory = $true)][string]$Id)
    return "MTF_$Id"
}

function Get-ReferenceBookmarkName {
    param([Parameter(Mandatory = $true)][string]$Id)
    return "MTR_$Id"
}

function Get-FormulaIdForShape {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        $Shape
    )

    $shapeRange = $Shape.Range
    try {
        foreach ($bookmarkName in @($Document.Bookmarks | ForEach-Object Name)) {
            if ($bookmarkName -notmatch '^MTF_(.+)$') {
                continue
            }

            $bookmark = $Document.Bookmarks.Item($bookmarkName)
            $bookmarkRange = $bookmark.Range
            try {
                if (
                    $bookmarkRange.Start -le $shapeRange.Start -and
                    $bookmarkRange.End -ge $shapeRange.End
                ) {
                    return $Matches[1]
                }
            }
            finally {
                Release-ComObject $bookmarkRange
                Release-ComObject $bookmark
            }
        }
    }
    finally {
        Release-ComObject $shapeRange
    }

    return $null
}

function Set-FormulaBookmark {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        [string]$Id,

        [Parameter(Mandatory = $true)]
        $Shape
    )

    if (-not (Test-FormulaId -Id $Id)) {
        throw "Invalid formula id '$Id'. Use a letter followed by at most 27 letters, digits, or underscores."
    }

    $name = Get-FormulaBookmarkName -Id $Id
    if ($Document.Bookmarks.Exists($name)) {
        $old = $Document.Bookmarks.Item($name)
        try { $old.Delete() } finally { Release-ComObject $old }
    }

    $shapeRange = $Shape.Range.Duplicate
    try {
        $bookmark = $Document.Bookmarks.Add($name, $shapeRange)
        Release-ComObject $bookmark
    }
    finally {
        Release-ComObject $shapeRange
    }
}

function Ensure-FormulaIds {
    param(
        [Parameter(Mandatory = $true)]
        $Document
    )

    $used = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
    foreach ($bookmarkName in @($Document.Bookmarks | ForEach-Object Name)) {
        if ($bookmarkName -match '^MTF_(.+)$') {
            [void]$used.Add($Matches[1])
        }
    }

    $next = 1
    for ($index = 1; $index -le $Document.InlineShapes.Count; $index++) {
        $shape = $null
        try {
            $shape = $Document.InlineShapes.Item($index)
            if (-not (Test-MathTypeInlineShape -Shape $shape)) {
                continue
            }

            $id = Get-FormulaIdForShape -Document $Document -Shape $shape
            if (-not [string]::IsNullOrWhiteSpace($id)) {
                [void]$used.Add($id)
                continue
            }

            do {
                $id = 'eq_{0:D4}' -f $next
                $next++
            } while ($used.Contains($id))

            Set-FormulaBookmark -Document $Document -Id $id -Shape $shape
            [void]$used.Add($id)
        }
        finally {
            Release-ComObject $shape
        }
    }
}

function Get-ParagraphIndex {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        $Paragraph,

        $IndexByStart
    )

    $start = [int]$Paragraph.Range.Start
    if ($null -ne $IndexByStart -and $IndexByStart.ContainsKey($start)) {
        return [int]$IndexByStart[$start]
    }
    for ($index = 1; $index -le $Document.Paragraphs.Count; $index++) {
        $candidate = $Document.Paragraphs.Item($index)
        try {
            if ([int]$candidate.Range.Start -eq $start) {
                return $index
            }
        }
        finally {
            Release-ComObject $candidate
        }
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

function Resolve-FormulaContext {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        [string]$Id
    )

    $bookmarkName = Get-FormulaBookmarkName -Id $Id
    if (-not $Document.Bookmarks.Exists($bookmarkName)) {
        throw "Formula id '$Id' does not exist in this document."
    }

    $bookmark = $Document.Bookmarks.Item($bookmarkName)
    $bookmarkRange = $bookmark.Range
    $shape = $null
    $paragraph = $null
    $numberField = $null
    $shapeRange = $null
    $numberCode = $null

    try {
        for ($index = 1; $index -le $bookmarkRange.InlineShapes.Count; $index++) {
            $candidate = $bookmarkRange.InlineShapes.Item($index)
            if (Test-MathTypeInlineShape -Shape $candidate) {
                $shape = $candidate
                break
            }
            Release-ComObject $candidate
        }

        if ($null -eq $shape) {
            # A bookmark may collapse to the OLE start after some Word edits.
            $probeEnd = [Math]::Min($Document.Content.End, $bookmarkRange.Start + 2)
            $probe = $Document.Range($bookmarkRange.Start, $probeEnd)
            try {
                for ($index = 1; $index -le $probe.InlineShapes.Count; $index++) {
                    $candidate = $probe.InlineShapes.Item($index)
                    if (Test-MathTypeInlineShape -Shape $candidate) {
                        $shape = $candidate
                        break
                    }
                    Release-ComObject $candidate
                }
            }
            finally {
                Release-ComObject $probe
            }
        }

        if ($null -eq $shape) {
            throw "Bookmark '$bookmarkName' does not contain a MathType OLE object."
        }

        $shapeRange = $shape.Range
        $paragraph = $shapeRange.Paragraphs.First
        $numberField = Get-NativeNumberField -Paragraph $paragraph
        $layout = 'inline'

        if ($null -ne $numberField) {
            $numberCode = $numberField.Code
            $layout = if ($numberCode.Start -lt $shapeRange.Start) {
                'left-numbered'
            }
            else {
                'right-numbered'
            }
        }
        else {
            $visibleText = [Text.RegularExpressions.Regex]::Replace(
                [string]$paragraph.Range.Text,
                '[\x00-\x1F\uFFFC]',
                ''
            ).Trim()
            if ($paragraph.Range.InlineShapes.Count -eq 1 -and $visibleText.Length -eq 0) {
                $layout = 'display'
            }
        }

        return [pscustomobject]@{
            Id = $Id
            Bookmark = $bookmark
            BookmarkRange = $bookmarkRange
            Shape = $shape
            ShapeRange = $shapeRange
            Paragraph = $paragraph
            NumberField = $numberField
            NumberCode = $numberCode
            Layout = $layout
        }
    }
    catch {
        Release-ComObject $numberCode
        Release-ComObject $numberField
        Release-ComObject $paragraph
        Release-ComObject $shapeRange
        Release-ComObject $shape
        Release-ComObject $bookmarkRange
        Release-ComObject $bookmark
        throw
    }
}

function Release-FormulaContext {
    param($Context)

    if ($null -eq $Context) {
        return
    }

    Release-ComObject $Context.NumberCode
    Release-ComObject $Context.NumberField
    Release-ComObject $Context.Paragraph
    Release-ComObject $Context.ShapeRange
    Release-ComObject $Context.Shape
    Release-ComObject $Context.BookmarkRange
    Release-ComObject $Context.Bookmark
}

function Get-PropertyValue {
    param(
        [Parameter(Mandatory = $true)]
        $Object,

        [Parameter(Mandatory = $true)]
        [string]$Name,

        $Default = $null,

        [switch]$Required
    )

    if ($Object.PSObject.Properties.Name -contains $Name) {
        return $Object.$Name
    }

    if ($Required) {
        throw "Operation is missing required property '$Name'."
    }

    return $Default
}

function Find-TextRange {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        [string]$Text,

        [int]$Occurrence = 1
    )

    if ($Occurrence -lt 1) {
        throw 'Text occurrence must be 1 or greater.'
    }

    $searchStart = $Document.Content.Start
    for ($current = 1; $current -le $Occurrence; $current++) {
        $range = $Document.Range($searchStart, $Document.Content.End)
        $find = $range.Find
        $find.ClearFormatting()
        $find.Text = $Text
        $find.Forward = $true
        $find.Wrap = 0
        $find.Format = $false
        $find.MatchCase = $true
        $find.MatchWildcards = $false

        if (-not $find.Execute()) {
            Release-ComObject $find
            Release-ComObject $range
            throw "Could not find occurrence $Occurrence of text '$Text'."
        }

        Release-ComObject $find
        if ($current -eq $Occurrence) {
            return $range
        }

        $searchStart = $range.End
        Release-ComObject $range
    }
}

function Resolve-InlineLocationRange {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        $Location
    )

    $type = ([string](Get-PropertyValue -Object $Location -Name 'type' -Required)).ToLowerInvariant()
    $position = ([string](Get-PropertyValue -Object $Location -Name 'position' -Default 'after')).ToLowerInvariant()
    $range = $null
    $context = $null
    $paragraph = $null

    try {
        if ($type -eq 'document_start') {
            $range = $Document.Range($Document.Content.Start, $Document.Content.Start)
        }
        elseif ($type -eq 'document_end') {
            $positionValue = $Document.Content.End - 1
            $range = $Document.Range($positionValue, $positionValue)
        }
        elseif ($type -eq 'text') {
            $text = [string](Get-PropertyValue -Object $Location -Name 'value' -Required)
            $occurrence = [int](Get-PropertyValue -Object $Location -Name 'occurrence' -Default 1)
            $range = Find-TextRange -Document $Document -Text $text -Occurrence $occurrence
            if ($position -in @('before', 'start')) {
                $range.Collapse(1)
            }
            elseif ($position -in @('after', 'end')) {
                $range.Collapse(0)
            }
            else {
                throw "Unsupported text position '$position'."
            }
        }
        elseif ($type -eq 'formula') {
            $id = [string](Get-PropertyValue -Object $Location -Name 'id' -Required)
            $context = Resolve-FormulaContext -Document $Document -Id $id
            if ($position -in @('before', 'start')) {
                $range = $Document.Range($context.ShapeRange.Start, $context.ShapeRange.Start)
            }
            elseif ($position -in @('after', 'end')) {
                $range = $Document.Range($context.ShapeRange.End, $context.ShapeRange.End)
            }
            else {
                throw "Unsupported formula position '$position'."
            }
        }
        elseif ($type -eq 'paragraph') {
            $index = [int](Get-PropertyValue -Object $Location -Name 'index' -Required)
            if ($index -lt 1 -or $index -gt $Document.Paragraphs.Count) {
                throw "Paragraph index $index is out of range."
            }
            $paragraph = $Document.Paragraphs.Item($index)
            if ($position -in @('before', 'start')) {
                $range = $Document.Range($paragraph.Range.Start, $paragraph.Range.Start)
            }
            elseif ($position -in @('after', 'end')) {
                $end = $paragraph.Range.End - 1
                $range = $Document.Range($end, $end)
            }
            else {
                throw "Unsupported paragraph position '$position'."
            }
        }
        else {
            throw "Unsupported location type '$type'."
        }

        return $range
    }
    finally {
        Release-ComObject $paragraph
        Release-FormulaContext $context
    }
}

function Resolve-AnchorParagraph {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        $Location
    )

    $type = ([string](Get-PropertyValue -Object $Location -Name 'type' -Required)).ToLowerInvariant()
    $context = $null
    $range = $null

    try {
        if ($type -eq 'formula') {
            $id = [string](Get-PropertyValue -Object $Location -Name 'id' -Required)
            $context = Resolve-FormulaContext -Document $Document -Id $id
            return $context.Paragraph.Range.Duplicate.Paragraphs.First
        }

        if ($type -eq 'paragraph') {
            $index = [int](Get-PropertyValue -Object $Location -Name 'index' -Required)
            if ($index -lt 1 -or $index -gt $Document.Paragraphs.Count) {
                throw "Paragraph index $index is out of range."
            }
            return $Document.Paragraphs.Item($index)
        }

        if ($type -eq 'document_start') {
            return $Document.Paragraphs.First
        }

        if ($type -eq 'document_end') {
            return $Document.Paragraphs.Last
        }

        if ($type -eq 'text') {
            $text = [string](Get-PropertyValue -Object $Location -Name 'value' -Required)
            $occurrence = [int](Get-PropertyValue -Object $Location -Name 'occurrence' -Default 1)
            $range = Find-TextRange -Document $Document -Text $text -Occurrence $occurrence
            return $range.Paragraphs.First
        }

        throw "Unsupported location type '$type' for a display formula."
    }
    finally {
        Release-ComObject $range
        Release-FormulaContext $context
    }
}

function New-StandaloneParagraph {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        $Location
    )

    $type = ([string](Get-PropertyValue -Object $Location -Name 'type' -Required)).ToLowerInvariant()
    $position = ([string](Get-PropertyValue -Object $Location -Name 'position' -Default 'after')).ToLowerInvariant()

    if ($type -eq 'document_end') {
        return $Document.Paragraphs.Add()
    }

    $anchor = Resolve-AnchorParagraph -Document $Document -Location $Location
    $insertRange = $null
    try {
        if ($position -in @('before', 'start')) {
            $insertRange = $Document.Range($anchor.Range.Start, $anchor.Range.Start)
        }
        elseif ($position -in @('after', 'end')) {
            $insertRange = $Document.Range($anchor.Range.End, $anchor.Range.End)
        }
        else {
            throw "Unsupported display insertion position '$position'."
        }

        return $Document.Paragraphs.Add($insertRange)
    }
    finally {
        Release-ComObject $insertRange
        Release-ComObject $anchor
    }
}

function Insert-MathTypeOleFromTex {
    param(
        [Parameter(Mandatory = $true)]
        $Word,

        [Parameter(Mandatory = $true)]
        $TargetDocument,

        [Parameter(Mandatory = $true)]
        $TargetRange,

        [Parameter(Mandatory = $true)]
        [AllowEmptyString()]
        [string]$TeX,

        [switch]$Display,

        $ConversionBatch,

        [int]$OperationIndex = 0
    )

    if ([string]::IsNullOrWhiteSpace($TeX)) {
        throw 'Formula TeX cannot be empty.'
    }

    $temporary = $null
    $sourceShape = $null
    $sourceBookmark = $null
    $sourceRange = $null
    $sourceFormatted = $null
    $targetStart = [int]$TargetRange.Start

    try {
        if ($null -ne $ConversionBatch) {
            $batchKey = [string]$OperationIndex
            if (-not $ConversionBatch.Bookmarks.ContainsKey($batchKey)) {
                throw "The batch converter has no prepared formula for operation $OperationIndex."
            }
            $sourceBookmark = $ConversionBatch.Document.Bookmarks.Item(
                [string]$ConversionBatch.Bookmarks[$batchKey]
            )
            $sourceRange = $sourceBookmark.Range
        }
        else {
            Write-EditTrace "Creating temporary document for TeX: $TeX"
            $temporary = $Word.Documents.Add()
            $temporary.Content.Text = if ($Display) {
                '\[' + $TeX + '\]'
            }
            else {
                '$' + $TeX + '$'
            }
            $temporary.Activate()
            $temporary.Content.Select()
            Write-EditTrace 'Calling MathType TeX toggle.'
            [void](Invoke-MathTypeToggle -Word $Word)
            Write-EditTrace 'MathType TeX toggle returned.'

            if ((Get-MathTypeObjectCount -Document $temporary) -ne 1) {
                throw "MathType did not convert TeX to exactly one OLE object: $TeX"
            }

            for ($index = 1; $index -le $temporary.InlineShapes.Count; $index++) {
                $candidate = $temporary.InlineShapes.Item($index)
                if (Test-MathTypeInlineShape -Shape $candidate) {
                    $sourceShape = $candidate
                    break
                }
                Release-ComObject $candidate
            }

            if ($null -eq $sourceShape) {
                throw 'The temporary document contains no inline MathType OLE shape.'
            }

            $sourceRange = $sourceShape.Range
        }
        $sourceFormatted = $sourceRange.FormattedText
        $TargetDocument.Activate()
        Write-EditTrace "Pasting MathType OLE at target position $targetStart."
        $TargetRange.FormattedText = $sourceFormatted
        Write-EditTrace 'MathType OLE paste returned.'
        if ($null -ne $sourceShape) {
            # Removing the source OLE before closing the throwaway document avoids
            # a long MathType/Word shutdown handshake. The pasted target is already
            # an independent embedded Equation.DSMT object at this point.
            [void]$sourceShape.Delete()
            Write-EditTrace 'Temporary source OLE deleted.'
        }
    }
    finally {
        Release-ComObject $sourceFormatted
        Release-ComObject $sourceRange
        Release-ComObject $sourceBookmark
        Release-ComObject $sourceShape
        if ($null -ne $temporary) {
            try {
                $temporary.Saved = $true
                $temporary.Close()
                Write-EditTrace 'Temporary document closed.'
            }
            catch {
            }
            Release-ComObject $temporary
        }
        $TargetDocument.Activate()
    }

    $probeEnd = [Math]::Min($TargetDocument.Content.End, $targetStart + 2)
    $probe = $TargetDocument.Range($targetStart, $probeEnd)
    try {
        for ($index = 1; $index -le $probe.InlineShapes.Count; $index++) {
            $shape = $probe.InlineShapes.Item($index)
            if (Test-MathTypeInlineShape -Shape $shape) {
                return $shape
            }
            Release-ComObject $shape
        }
    }
    finally {
        Release-ComObject $probe
    }

    # Word sometimes leaves a collapsed target Range at the character before
    # the pasted OLE. Every pre-existing formula already has an MTF_* bookmark,
    # so the newly pasted, still-unbookmarked object is an unambiguous fallback.
    $nearest = $null
    $nearestDistance = [int]::MaxValue
    for ($index = 1; $index -le $TargetDocument.InlineShapes.Count; $index++) {
        $candidate = $TargetDocument.InlineShapes.Item($index)
        if (-not (Test-MathTypeInlineShape -Shape $candidate)) {
            Release-ComObject $candidate
            continue
        }
        if (-not [string]::IsNullOrWhiteSpace((Get-FormulaIdForShape -Document $TargetDocument -Shape $candidate))) {
            Release-ComObject $candidate
            continue
        }

        $candidateRange = $candidate.Range
        try {
            $distance = [Math]::Abs([int]$candidateRange.Start - $targetStart)
        }
        finally {
            Release-ComObject $candidateRange
        }
        if ($distance -lt $nearestDistance) {
            Release-ComObject $nearest
            $nearest = $candidate
            $nearestDistance = $distance
        }
        else {
            Release-ComObject $candidate
        }
    }
    if ($null -ne $nearest) {
        Write-EditTrace "Located new unbookmarked MathType OLE at distance $nearestDistance."
        return $nearest
    }

    throw 'The MathType OLE object was created but could not be located in the target document.'
}

function Get-BookmarkNames {
    param(
        [Parameter(Mandatory = $true)]
        $Document
    )

    $names = [Collections.Generic.List[string]]::new()
    for ($index = 1; $index -le $Document.Bookmarks.Count; $index++) {
        $bookmark = $null
        try {
            $bookmark = $Document.Bookmarks.Item($index)
            $names.Add([string]$bookmark.Name)
        }
        finally {
            Release-ComObject $bookmark
        }
    }
    return @($names)
}

function Get-NativeReferenceFields {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [string]$TargetBookmark
    )

    $records = [Collections.Generic.List[object]]::new()
    for ($index = 1; $index -le $Document.Fields.Count; $index++) {
        $field = $null
        $codeRange = $null
        try {
            $field = $Document.Fields.Item($index)
            $codeRange = $field.Code
            $code = ([string]$codeRange.Text).Trim()
            if ($code -notmatch '(?i)^GOTOBUTTON\s+(ZEqnNum[A-Za-z0-9_]+)\b') {
                continue
            }

            $target = [string]$Matches[1]
            if (-not [string]::IsNullOrWhiteSpace($TargetBookmark) -and $target -ne $TargetBookmark) {
                continue
            }

            $records.Add([pscustomobject]@{
                Field = $field
                TargetBookmark = $target
                CodeStart = [int]$codeRange.Start
            })
            $field = $null
        }
        finally {
            Release-ComObject $codeRange
            Release-ComObject $field
        }
    }

    return @($records)
}

function Release-NativeReferenceRecords {
    param([object[]]$Records)

    foreach ($record in @($Records)) {
        if ($null -ne $record) {
            Release-ComObject $record.Field
        }
    }
}

function Get-TargetNumberBookmarkNames {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        $Context
    )

    if ($null -eq $Context.NumberField) {
        return @()
    }

    $fieldCode = $null
    $fieldResult = $null
    $paragraphRange = $null
    try {
        $fieldCode = $Context.NumberField.Code
        $fieldResult = $Context.NumberField.Result
        $paragraphRange = $Context.Paragraph.Range
        $fieldStart = [Math]::Max([int]$paragraphRange.Start, [int]$fieldCode.Start - 1)
        $fieldEnd = [Math]::Min([int]$paragraphRange.End, [int]$fieldResult.End + 1)
        $names = [Collections.Generic.List[string]]::new()

        foreach ($bookmarkName in (Get-BookmarkNames -Document $Document)) {
            if ($bookmarkName -notmatch '^ZEqnNum') {
                continue
            }

            $bookmark = $null
            $range = $null
            try {
                $bookmark = $Document.Bookmarks.Item($bookmarkName)
                $range = $bookmark.Range
                if ($range.Start -ge $fieldStart -and $range.End -le $fieldEnd) {
                    $names.Add($bookmarkName)
                }
            }
            finally {
                Release-ComObject $range
                Release-ComObject $bookmark
            }
        }
        return @($names)
    }
    finally {
        Release-ComObject $paragraphRange
        Release-ComObject $fieldResult
        Release-ComObject $fieldCode
    }
}

function Get-FieldBookmarkRange {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        $Field
    )

    $code = $null
    $result = $null
    try {
        $code = $Field.Code
        $result = $Field.Result
        $start = [Math]::Max([int]$Document.Content.Start, [int]$code.Start - 1)
        $end = [Math]::Min([int]$Document.Content.End, [int]$result.End + 1)
        return $Document.Range($start, $end)
    }
    finally {
        Release-ComObject $result
        Release-ComObject $code
    }
}

function Get-ReferenceIdForField {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        $Field
    )

    $fieldRange = Get-FieldBookmarkRange -Document $Document -Field $Field
    try {
        foreach ($bookmarkName in (Get-BookmarkNames -Document $Document)) {
            if ($bookmarkName -notmatch '^MTR_(.+)$') {
                continue
            }
            $candidateId = [string]$Matches[1]
            $bookmark = $null
            $range = $null
            try {
                $bookmark = $Document.Bookmarks.Item($bookmarkName)
                $range = $bookmark.Range
                if ($range.Start -le $fieldRange.Start -and $range.End -ge $fieldRange.End) {
                    return $candidateId
                }
            }
            finally {
                Release-ComObject $range
                Release-ComObject $bookmark
            }
        }
    }
    finally {
        Release-ComObject $fieldRange
    }
    return $null
}

function Set-ReferenceBookmark {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        [string]$Id,

        [Parameter(Mandatory = $true)]
        $Field
    )

    if (-not (Test-FormulaId -Id $Id)) {
        throw "Invalid reference id '$Id'. Use a letter followed by at most 27 letters, digits, or underscores."
    }

    $name = Get-ReferenceBookmarkName -Id $Id
    if ($Document.Bookmarks.Exists($name)) {
        throw "Reference id '$Id' already exists."
    }

    $range = Get-FieldBookmarkRange -Document $Document -Field $Field
    try {
        $bookmark = $Document.Bookmarks.Add($name, $range)
        Release-ComObject $bookmark
    }
    finally {
        Release-ComObject $range
    }
}

function Ensure-ReferenceIds {
    param(
        [Parameter(Mandatory = $true)]
        $Document
    )

    $used = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
    foreach ($bookmarkName in (Get-BookmarkNames -Document $Document)) {
        if ($bookmarkName -match '^MTR_(.+)$') {
            [void]$used.Add([string]$Matches[1])
        }
    }

    $next = 1
    $records = @(Get-NativeReferenceFields -Document $Document)
    try {
        foreach ($record in $records) {
            $id = Get-ReferenceIdForField -Document $Document -Field $record.Field
            if (-not [string]::IsNullOrWhiteSpace($id)) {
                [void]$used.Add($id)
                continue
            }

            do {
                $id = 'ref_{0:D4}' -f $next
                $next++
            } while ($used.Contains($id))
            Set-ReferenceBookmark -Document $Document -Id $id -Field $record.Field
            [void]$used.Add($id)
        }
    }
    finally {
        Release-NativeReferenceRecords -Records $records
    }
}

function Add-NativeMathTypeReference {
    param(
        [Parameter(Mandatory = $true)]
        $Word,

        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        $Operation
    )

    $targetId = [string](Get-PropertyValue -Object $Operation -Name 'target_id' -Required)
    $location = Get-PropertyValue -Object $Operation -Name 'location' -Required
    $referenceId = [string](Get-PropertyValue -Object $Operation -Name 'id' -Default '')
    $prefix = [string](Get-PropertyValue -Object $Operation -Name 'prefix' -Default '')
    $suffix = [string](Get-PropertyValue -Object $Operation -Name 'suffix' -Default '')
    if (-not [string]::IsNullOrWhiteSpace($referenceId) -and -not (Test-FormulaId -Id $referenceId)) {
        throw "Invalid reference id '$referenceId'."
    }
    if (-not [string]::IsNullOrWhiteSpace($referenceId) -and $Document.Bookmarks.Exists((Get-ReferenceBookmarkName -Id $referenceId))) {
        throw "Reference id '$referenceId' already exists."
    }

    $context = $null
    $destination = $null
    $placeholder = $null
    $placeholderBookmark = $null
    $before = $null
    $after = $null
    $newRecord = $null
    try {
        $context = Resolve-FormulaContext -Document $Document -Id $targetId
        if ($null -eq $context.NumberField) {
            throw "Formula '$targetId' is not natively numbered; MathType can only create a native reference to a numbered formula."
        }

        $before = @(Get-NativeReferenceFields -Document $Document)
        $knownStarts = [Collections.Generic.HashSet[int]]::new()
        foreach ($record in $before) {
            [void]$knownStarts.Add([int]$record.CodeStart)
        }

        $destination = Resolve-InlineLocationRange -Document $Document -Location $location
        if ($prefix.Length -gt 0) {
            $destination.Text = $prefix
            $destination.Collapse(0)
        }
        $placeholderStart = [int]$destination.Start
        $placeholder = $Document.Range($placeholderStart, $placeholderStart)
        $placeholder.Text = 'equation reference goes here'
        $placeholderEnd = [int]$placeholder.End
        if ($suffix.Length -gt 0) {
            $suffixRange = $Document.Range($placeholderEnd, $placeholderEnd)
            try { $suffixRange.Text = $suffix } finally { Release-ComObject $suffixRange }
        }

        if ($Document.Bookmarks.Exists('MTReference')) {
            throw "The document already contains MathType's temporary MTReference bookmark. Remove the unfinished reference before trying again."
        }
        $placeholderBookmark = $Document.Bookmarks.Add('MTReference', $placeholder)

        $Document.Activate()
        $context.NumberField.Select()
        [void](Invoke-MathTypeMacro -Word $Word -Candidates @(
            'MathTypeCommands.MTPlaceRef.DlgMain',
            'MathTypeCommands.UILib.MTPlaceRef'
        ))

        if ($Document.Bookmarks.Exists('MTReference')) {
            throw 'MathType did not consume the MTReference placeholder.'
        }

        $after = @(Get-NativeReferenceFields -Document $Document)
        $candidates = @($after | Where-Object { -not $knownStarts.Contains([int]$_.CodeStart) })
        if ($candidates.Count -ne 1) {
            throw "MathType reference creation produced $($candidates.Count) new GOTOBUTTON fields; expected exactly one."
        }
        $newRecord = $candidates[0]

        $targetBookmarks = Get-TargetNumberBookmarkNames -Document $Document -Context $context
        if ($targetBookmarks -notcontains $newRecord.TargetBookmark) {
            throw "The new reference points to '$($newRecord.TargetBookmark)', not to formula '$targetId'."
        }

        if (-not [string]::IsNullOrWhiteSpace($referenceId)) {
            Set-ReferenceBookmark -Document $Document -Id $referenceId -Field $newRecord.Field
        }
    }
    finally {
        Release-NativeReferenceRecords -Records $after
        Release-NativeReferenceRecords -Records $before
        Release-ComObject $placeholderBookmark
        Release-ComObject $placeholder
        Release-ComObject $destination
        Release-FormulaContext $context
    }
}

function Replace-MathTypeFormula {
    param(
        [Parameter(Mandatory = $true)]
        $Word,

        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        $Operation,

        $ConversionBatch,

        [int]$OperationIndex = 0
    )

    $id = [string](Get-PropertyValue -Object $Operation -Name 'id' -Required)
    $tex = [string](Get-PropertyValue -Object $Operation -Name 'tex' -Required)
    $requestedLayout = [string](Get-PropertyValue -Object $Operation -Name 'layout' -Default '')
    $context = $null
    $target = $null
    $shape = $null
    try {
        $context = Resolve-FormulaContext -Document $Document -Id $id
        if (-not [string]::IsNullOrWhiteSpace($requestedLayout) -and $requestedLayout -ne $context.Layout) {
            throw "Replacing formula '$id' cannot change its layout from '$($context.Layout)' to '$requestedLayout'. Delete and insert it at the desired location instead."
        }

        $start = [int]$context.ShapeRange.Start
        $display = $context.Layout -ne 'inline'
        $context.Bookmark.Delete()
        [void]$context.Shape.Delete()
        Release-FormulaContext $context
        $context = $null

        $target = $Document.Range($start, $start)
        $shape = Insert-MathTypeOleFromTex -Word $Word -TargetDocument $Document -TargetRange $target -TeX $tex -Display:$display -ConversionBatch $ConversionBatch -OperationIndex $OperationIndex
        Set-FormulaBookmark -Document $Document -Id $id -Shape $shape
    }
    finally {
        Release-ComObject $shape
        Release-ComObject $target
        Release-FormulaContext $context
    }
}

function Insert-NewMathTypeFormula {
    param(
        [Parameter(Mandatory = $true)]
        $Word,

        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        $Operation,

        $ConversionBatch,

        [int]$OperationIndex = 0
    )

    $id = [string](Get-PropertyValue -Object $Operation -Name 'id' -Required)
    $tex = [string](Get-PropertyValue -Object $Operation -Name 'tex' -Required)
    $layout = ([string](Get-PropertyValue -Object $Operation -Name 'layout' -Default 'inline')).ToLowerInvariant()
    $location = Get-PropertyValue -Object $Operation -Name 'location' -Required
    $prefix = [string](Get-PropertyValue -Object $Operation -Name 'prefix' -Default '')
    $suffix = [string](Get-PropertyValue -Object $Operation -Name 'suffix' -Default '')

    if (-not (Test-FormulaId -Id $id)) {
        throw "Invalid formula id '$id'."
    }
    if ($Document.Bookmarks.Exists((Get-FormulaBookmarkName -Id $id))) {
        throw "Formula id '$id' already exists."
    }
    if ($layout -notin @('inline', 'display', 'right-numbered', 'left-numbered')) {
        throw "Unsupported layout '$layout'."
    }
    if ($layout -ne 'inline' -and ($prefix.Length -gt 0 -or $suffix.Length -gt 0)) {
        throw 'Prefix and suffix are only valid for inline formulas.'
    }

    $range = $null
    $paragraph = $null
    $shape = $null
    try {
        if ($layout -eq 'inline') {
            $range = Resolve-InlineLocationRange -Document $Document -Location $location
            if ($prefix.Length -gt 0) {
                $range.Text = $prefix
                $range.Collapse(0)
            }
            $shape = Insert-MathTypeOleFromTex -Word $Word -TargetDocument $Document -TargetRange $range -TeX $tex -ConversionBatch $ConversionBatch -OperationIndex $OperationIndex
            if ($suffix.Length -gt 0) {
                $suffixRange = $Document.Range($shape.Range.End, $shape.Range.End)
                try { $suffixRange.Text = $suffix } finally { Release-ComObject $suffixRange }
            }
            Set-FormulaBookmark -Document $Document -Id $id -Shape $shape
            return
        }

        $paragraph = New-StandaloneParagraph -Document $Document -Location $location
        $range = $Document.Range($paragraph.Range.Start, $paragraph.Range.Start)
        $shape = Insert-MathTypeOleFromTex -Word $Word -TargetDocument $Document -TargetRange $range -TeX $tex -Display -ConversionBatch $ConversionBatch -OperationIndex $OperationIndex

        if ($layout -eq 'display') {
            $paragraph.Range.ParagraphFormat.Alignment = 1
            $paragraph.Range.ParagraphFormat.SpaceBefore = 6
            $paragraph.Range.ParagraphFormat.SpaceAfter = 6
        }
        else {
            # The original V2 pipeline converts display TeX in place, leaving
            # one positioning tab before the OLE. Because this incremental
            # factory copies only the OLE, recreate that tab before applying
            # MathType's native right/left numbering macro.
            $positioningTab = $Document.Range($shape.Range.Start, $shape.Range.Start)
            try { $positioningTab.Text = "`t" } finally { Release-ComObject $positioningTab }
            Add-NativeNumberToParagraph -Word $Word -Document $Document -Paragraph $paragraph -Layout $layout

            # Reacquire the shifted shape so its stable bookmark covers exactly
            # the final OLE range after tabs and number fields were inserted.
            Release-ComObject $shape
            $shape = $null
            for ($shapeIndex = 1; $shapeIndex -le $paragraph.Range.InlineShapes.Count; $shapeIndex++) {
                $candidate = $paragraph.Range.InlineShapes.Item($shapeIndex)
                if (Test-MathTypeInlineShape -Shape $candidate) {
                    $shape = $candidate
                    break
                }
                Release-ComObject $candidate
            }
            if ($null -eq $shape) {
                throw 'The numbered paragraph lost its MathType OLE after native number insertion.'
            }
        }
        Set-FormulaBookmark -Document $Document -Id $id -Shape $shape
    }
    finally {
        Release-ComObject $shape
        Release-ComObject $paragraph
        Release-ComObject $range
    }
}

function Remove-NativeReferenceRecords {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        [object[]]$Records
    )

    foreach ($record in @($Records | Sort-Object CodeStart -Descending)) {
        $id = Get-ReferenceIdForField -Document $Document -Field $record.Field
        if (-not [string]::IsNullOrWhiteSpace($id)) {
            $bookmarkName = Get-ReferenceBookmarkName -Id $id
            if ($Document.Bookmarks.Exists($bookmarkName)) {
                $bookmark = $Document.Bookmarks.Item($bookmarkName)
                try { $bookmark.Delete() } finally { Release-ComObject $bookmark }
            }
        }
        [void]$record.Field.Delete()
    }
}

function Remove-MathTypeFormula {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        $Operation
    )

    $id = [string](Get-PropertyValue -Object $Operation -Name 'id' -Required)
    $deleteReferences = [bool](Get-PropertyValue -Object $Operation -Name 'delete_references' -Default $false)
    $context = $null
    $references = $null
    $paragraphRange = $null
    try {
        $context = Resolve-FormulaContext -Document $Document -Id $id
        $targetBookmarks = Get-TargetNumberBookmarkNames -Document $Document -Context $context
        $referenceList = [Collections.Generic.List[object]]::new()
        foreach ($targetBookmark in $targetBookmarks) {
            foreach ($record in (Get-NativeReferenceFields -Document $Document -TargetBookmark $targetBookmark)) {
                $referenceList.Add($record)
            }
        }
        $references = @($referenceList)

        if ($references.Count -gt 0 -and -not $deleteReferences) {
            throw "Formula '$id' has $($references.Count) native reference(s). Set delete_references to true to delete them together."
        }
        if ($references.Count -gt 0) {
            Remove-NativeReferenceRecords -Document $Document -Records $references
        }

        $context.Bookmark.Delete()
        if ($null -ne $context.NumberField) {
            [void]$context.NumberField.Delete()
        }
        [void]$context.Shape.Delete()

        if ($context.Layout -ne 'inline') {
            $paragraphRange = $context.Paragraph.Range.Duplicate
            if ($paragraphRange.InlineShapes.Count -eq 0 -and $paragraphRange.Fields.Count -eq 0) {
                $visible = [Text.RegularExpressions.Regex]::Replace(
                    [string]$paragraphRange.Text,
                    '[\x00-\x1F\uFFFC]',
                    ''
                ).Trim()
                if ($visible.Length -eq 0 -and $Document.Paragraphs.Count -gt 1) {
                    [void]$paragraphRange.Delete()
                }
            }
        }
    }
    finally {
        Release-ComObject $paragraphRange
        Release-NativeReferenceRecords -Records $references
        Release-FormulaContext $context
    }
}

function Remove-MathTypeReference {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        $Operation
    )

    $id = [string](Get-PropertyValue -Object $Operation -Name 'id' -Required)
    $bookmarkName = Get-ReferenceBookmarkName -Id $id
    if (-not $Document.Bookmarks.Exists($bookmarkName)) {
        throw "Reference id '$id' does not exist."
    }

    $bookmark = $null
    $range = $null
    $field = $null
    try {
        $bookmark = $Document.Bookmarks.Item($bookmarkName)
        $range = $bookmark.Range
        for ($index = 1; $index -le $range.Fields.Count; $index++) {
            $candidate = $range.Fields.Item($index)
            if ([string]$candidate.Code.Text -match '(?i)^\s*GOTOBUTTON\s+ZEqnNum') {
                $field = $candidate
                break
            }
            Release-ComObject $candidate
        }
        if ($null -eq $field) {
            throw "Reference bookmark '$bookmarkName' does not contain a native MathType GOTOBUTTON field."
        }
        $bookmark.Delete()
        [void]$field.Delete()
    }
    finally {
        Release-ComObject $field
        Release-ComObject $range
        Release-ComObject $bookmark
    }
}

function Rename-MathTypeFormulaId {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        $Operation
    )

    $oldId = [string](Get-PropertyValue -Object $Operation -Name 'id' -Required)
    $newId = [string](Get-PropertyValue -Object $Operation -Name 'new_id' -Required)
    if (-not (Test-FormulaId -Id $newId)) {
        throw "Invalid formula id '$newId'."
    }
    if ($Document.Bookmarks.Exists((Get-FormulaBookmarkName -Id $newId))) {
        throw "Formula id '$newId' already exists."
    }

    $context = $null
    try {
        $context = Resolve-FormulaContext -Document $Document -Id $oldId
        $context.Bookmark.Delete()
        Set-FormulaBookmark -Document $Document -Id $newId -Shape $context.Shape
    }
    finally {
        Release-FormulaContext $context
    }
}

function New-MathTypeConversionBatch {
    param(
        [Parameter(Mandatory = $true)]$Word,
        [Parameter(Mandatory = $true)]$Document,
        [Parameter(Mandatory = $true)][object[]]$Operations
    )

    $layouts = @{}
    foreach ($bookmarkName in (Get-BookmarkNames -Document $Document)) {
        if ($bookmarkName -notmatch '^MTF_(.+)$') { continue }
        $id = [string]$Matches[1]
        $context = $null
        try {
            $context = Resolve-FormulaContext -Document $Document -Id $id
            $layouts[$id] = [string]$context.Layout
        }
        finally { Release-FormulaContext $context }
    }

    $items = [Collections.Generic.List[object]]::new()
    for ($operationIndex = 1; $operationIndex -le $Operations.Count; $operationIndex++) {
        $operation = $Operations[$operationIndex - 1]
        $action = ([string](Get-PropertyValue -Object $operation -Name 'operation' -Required)).ToLowerInvariant()
        switch ($action) {
            'replace' {
                $id = [string](Get-PropertyValue -Object $operation -Name 'id' -Required)
                if (-not $layouts.ContainsKey($id)) { throw "Formula id '$id' does not exist in this document." }
                $layout = [string]$layouts[$id]
                $requestedLayout = [string](Get-PropertyValue -Object $operation -Name 'layout' -Default '')
                if (-not [string]::IsNullOrWhiteSpace($requestedLayout) -and $requestedLayout -ne $layout) {
                    throw "Replacing formula '$id' cannot change its layout from '$layout' to '$requestedLayout'. Delete and insert it at the desired location instead."
                }
                $items.Add([pscustomobject]@{
                    OperationIndex = $operationIndex
                    TeX = [string](Get-PropertyValue -Object $operation -Name 'tex' -Required)
                    Display = $layout -ne 'inline'
                })
            }
            'insert' {
                $id = [string](Get-PropertyValue -Object $operation -Name 'id' -Required)
                $layout = ([string](Get-PropertyValue -Object $operation -Name 'layout' -Default 'inline')).ToLowerInvariant()
                $layouts[$id] = $layout
                $items.Add([pscustomobject]@{
                    OperationIndex = $operationIndex
                    TeX = [string](Get-PropertyValue -Object $operation -Name 'tex' -Required)
                    Display = $layout -ne 'inline'
                })
            }
            'delete' {
                $id = [string](Get-PropertyValue -Object $operation -Name 'id' -Required)
                [void]$layouts.Remove($id)
            }
            'rename_id' {
                $id = [string](Get-PropertyValue -Object $operation -Name 'id' -Required)
                $newId = [string](Get-PropertyValue -Object $operation -Name 'new_id' -Required)
                if ($layouts.ContainsKey($id)) {
                    $layouts[$newId] = $layouts[$id]
                    [void]$layouts.Remove($id)
                }
            }
        }
    }

    if ($items.Count -eq 0) { return $null }

    $temporary = $null
    try {
        $temporary = $Word.Documents.Add()
        $markers = foreach ($item in $items) {
            if ([string]::IsNullOrWhiteSpace($item.TeX)) { throw 'Formula TeX cannot be empty.' }
            if ($item.Display) { '\[' + $item.TeX + '\]' } else { '$' + $item.TeX + '$' }
        }
        $temporary.Content.Text = $markers -join "`r"
        $temporary.Activate()
        $temporary.Content.Select()
        Write-EditTrace "Calling one MathType TeX toggle for $($items.Count) formula operation(s)."
        [void](Invoke-MathTypeToggle -Word $Word)

        $orderedShapes = [Collections.Generic.List[object]]::new()
        for ($shapeIndex = 1; $shapeIndex -le $temporary.InlineShapes.Count; $shapeIndex++) {
            $shape = $null
            $range = $null
            try {
                $shape = $temporary.InlineShapes.Item($shapeIndex)
                if (-not (Test-MathTypeInlineShape -Shape $shape)) { continue }
                $range = $shape.Range
                $orderedShapes.Add([pscustomobject]@{ Index = $shapeIndex; Start = [int]$range.Start })
            }
            finally {
                Release-ComObject $range
                Release-ComObject $shape
            }
        }
        if ($orderedShapes.Count -ne $items.Count) {
            throw "Batch MathType conversion expected $($items.Count) OLE object(s), found $($orderedShapes.Count)."
        }

        $bookmarks = @{}
        $orderedShapes = @($orderedShapes | Sort-Object Start)
        for ($itemIndex = 0; $itemIndex -lt $items.Count; $itemIndex++) {
            $shape = $null
            $range = $null
            $bookmark = $null
            try {
                $shape = $temporary.InlineShapes.Item([int]$orderedShapes[$itemIndex].Index)
                $range = $shape.Range.Duplicate
                $bookmarkName = 'MTBatch{0:D4}' -f ($itemIndex + 1)
                $bookmark = $temporary.Bookmarks.Add($bookmarkName, $range)
                $bookmarks[[string]$items[$itemIndex].OperationIndex] = $bookmarkName
            }
            finally {
                Release-ComObject $bookmark
                Release-ComObject $range
                Release-ComObject $shape
            }
        }

        return [pscustomobject]@{ Document = $temporary; Bookmarks = $bookmarks }
    }
    catch {
        if ($null -ne $temporary) {
            try { $temporary.Saved = $true; $temporary.Close() } catch {}
            Release-ComObject $temporary
        }
        throw
    }
}

function Close-MathTypeConversionBatch {
    param($Batch)

    if ($null -eq $Batch) { return }
    $document = $Batch.Document
    $content = $null
    try {
        $content = $document.Content
        [void]$content.Delete()
        $document.Saved = $true
        $document.Close()
    }
    catch {}
    finally {
        Release-ComObject $content
        Release-ComObject $document
    }
}

function Invoke-EditOperation {
    param(
        [Parameter(Mandatory = $true)]
        $Word,

        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        $Operation,

        $ConversionBatch,

        [int]$OperationIndex = 0
    )

    $action = ([string](Get-PropertyValue -Object $Operation -Name 'operation' -Required)).ToLowerInvariant()
    switch ($action) {
        'replace' {
            Replace-MathTypeFormula -Word $Word -Document $Document -Operation $Operation -ConversionBatch $ConversionBatch -OperationIndex $OperationIndex
            return 0
        }
        'insert' {
            Insert-NewMathTypeFormula -Word $Word -Document $Document -Operation $Operation -ConversionBatch $ConversionBatch -OperationIndex $OperationIndex
            return 1
        }
        'delete' {
            Remove-MathTypeFormula -Document $Document -Operation $Operation
            return -1
        }
        'reference' {
            Add-NativeMathTypeReference -Word $Word -Document $Document -Operation $Operation
            return 0
        }
        'delete_reference' {
            Remove-MathTypeReference -Document $Document -Operation $Operation
            return 0
        }
        'rename_id' {
            Rename-MathTypeFormulaId -Document $Document -Operation $Operation
            return 0
        }
        default {
            throw "Unsupported operation '$action'."
        }
    }
}

function Get-FormulaManifestRecords {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        $ParagraphIndexByStart
    )

    $ordered = [Collections.Generic.List[object]]::new()
    foreach ($bookmarkName in (Get-BookmarkNames -Document $Document)) {
        if ($bookmarkName -notmatch '^MTF_(.+)$') {
            continue
        }
        $bookmark = $null
        $range = $null
        try {
            $bookmark = $Document.Bookmarks.Item($bookmarkName)
            $range = $bookmark.Range
            $ordered.Add([pscustomobject]@{
                Id = [string]$Matches[1]
                Start = [int]$range.Start
            })
        }
        finally {
            Release-ComObject $range
            Release-ComObject $bookmark
        }
    }

    $records = [Collections.Generic.List[object]]::new()
    $ordinal = 0
    foreach ($item in @($ordered | Sort-Object Start)) {
        $context = $null
        try {
            $context = Resolve-FormulaContext -Document $Document -Id $item.Id
            $ordinal++
            $targetBookmarks = Get-TargetNumberBookmarkNames -Document $Document -Context $context
            $referenceCount = 0
            foreach ($targetBookmark in $targetBookmarks) {
                $references = @(Get-NativeReferenceFields -Document $Document -TargetBookmark $targetBookmark)
                try { $referenceCount += $references.Count } finally { Release-NativeReferenceRecords -Records $references }
            }

            $records.Add([ordered]@{
                id = $item.Id
                index = $ordinal
                paragraph = Get-ParagraphIndex -Document $Document -Paragraph $context.Paragraph -IndexByStart $ParagraphIndexByStart
                layout = $context.Layout
                number = if ($null -ne $context.NumberField) { Get-NativeNumberDisplayText -Paragraph $context.Paragraph } else { $null }
                reference_count = $referenceCount
                prog_id = [string]$context.Shape.OLEFormat.ProgID
            })
        }
        finally {
            Release-FormulaContext $context
        }
    }
    return @($records)
}

function Get-ReferenceManifestRecords {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        [object[]]$FormulaRecords,

        $ParagraphIndexByStart
    )

    $targetToFormula = @{}
    foreach ($formula in $FormulaRecords) {
        if ($formula.layout -notin @('right-numbered', 'left-numbered')) {
            continue
        }
        $context = $null
        try {
            $context = Resolve-FormulaContext -Document $Document -Id ([string]$formula.id)
            foreach ($targetBookmark in (Get-TargetNumberBookmarkNames -Document $Document -Context $context)) {
                $targetToFormula[$targetBookmark] = [string]$formula.id
            }
        }
        finally {
            Release-FormulaContext $context
        }
    }

    $records = [Collections.Generic.List[object]]::new()
    $references = @(Get-NativeReferenceFields -Document $Document)
    try {
        foreach ($record in @($references | Sort-Object CodeStart)) {
            $result = $null
            $paragraph = $null
            $outerCode = $null
            try {
                $id = Get-ReferenceIdForField -Document $Document -Field $record.Field
                $result = $record.Field.Result
                $paragraph = $result.Paragraphs.First
                $display = ([string]$result.Text).Trim()

                # GOTOBUTTON is an outer navigation field. Its visible value is
                # supplied by a nested REF field stored inside the outer code,
                # so Field.Result.Text may legitimately be empty through COM.
                if ([string]::IsNullOrWhiteSpace($display)) {
                    $outerCode = $record.Field.Code
                    for ($fieldIndex = 1; $fieldIndex -le $Document.Fields.Count; $fieldIndex++) {
                        $candidate = $null
                        $candidateCode = $null
                        $candidateResult = $null
                        try {
                            $candidate = $Document.Fields.Item($fieldIndex)
                            $candidateCode = $candidate.Code
                            $candidateText = ([string]$candidateCode.Text).Trim()
                            if (
                                $candidateCode.Start -ge $outerCode.Start -and
                                $candidateCode.End -le $outerCode.End -and
                                $candidateText -match ('(?i)^REF\s+' + [regex]::Escape($record.TargetBookmark) + '\b')
                            ) {
                                $candidateResult = $candidate.Result
                                $display = ([string]$candidateResult.Text).Trim()
                                break
                            }
                        }
                        finally {
                            Release-ComObject $candidateResult
                            Release-ComObject $candidateCode
                            Release-ComObject $candidate
                        }
                    }
                }
                $records.Add([ordered]@{
                    id = $id
                    paragraph = Get-ParagraphIndex -Document $Document -Paragraph $paragraph -IndexByStart $ParagraphIndexByStart
                    target_id = if ($targetToFormula.ContainsKey($record.TargetBookmark)) { $targetToFormula[$record.TargetBookmark] } else { $null }
                    target_bookmark = $record.TargetBookmark
                    display = $display
                })
            }
            finally {
                Release-ComObject $outerCode
                Release-ComObject $paragraph
                Release-ComObject $result
            }
        }
    }
    finally {
        Release-NativeReferenceRecords -Records $references
    }
    return @($records)
}

function New-MathTypeManifest {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        [string]$DocumentPath,

        [Parameter(Mandatory = $true)]
        [int]$ManagedRevision
    )

    $paragraphIndexByStart = New-ParagraphIndexByStart -Document $Document
    $formulas = @(Get-FormulaManifestRecords -Document $Document -ParagraphIndexByStart $paragraphIndexByStart)
    $references = @(Get-ReferenceManifestRecords -Document $Document -FormulaRecords $formulas -ParagraphIndexByStart $paragraphIndexByStart)
    return [ordered]@{
        schema = 'mathtype-word-assistant-manifest/v2'
        document = $DocumentPath
        generated_at = [DateTime]::Now.ToString('o')
        managed_revision = $ManagedRevision
        formula_count = $formulas.Count
        reference_count = $references.Count
        formulas = $formulas
        references = $references
    }
}

function Test-EditedMathTypeDocument {
    param(
        [Parameter(Mandatory = $true)]
        $Document,

        [Parameter(Mandatory = $true)]
        [int]$ExpectedObjectCount
    )

    $actualCount = Get-MathTypeObjectCount -Document $Document
    if ($actualCount -ne $ExpectedObjectCount) {
        throw "Verification failed: expected $ExpectedObjectCount MathType OLE objects, found $actualCount."
    }
    if ($Document.Bookmarks.Exists('MTReference')) {
        throw 'Verification failed: an unfinished MTReference bookmark remains.'
    }

    $formulaBookmarkCount = 0
    foreach ($bookmarkName in (Get-BookmarkNames -Document $Document)) {
        if ($bookmarkName -notmatch '^MTF_(.+)$') {
            continue
        }
        $formulaBookmarkCount++
        $context = $null
        try {
            $context = Resolve-FormulaContext -Document $Document -Id ([string]$Matches[1])
        }
        finally {
            Release-FormulaContext $context
        }
    }
    if ($formulaBookmarkCount -ne $actualCount) {
        throw "Verification failed: $actualCount MathType objects exist but $formulaBookmarkCount stable formula IDs were found."
    }

    $references = @(Get-NativeReferenceFields -Document $Document)
    try {
        foreach ($record in $references) {
            if (-not $Document.Bookmarks.Exists($record.TargetBookmark)) {
                throw "Verification failed: reference target '$($record.TargetBookmark)' does not exist."
            }
            $id = Get-ReferenceIdForField -Document $Document -Field $record.Field
            if ([string]::IsNullOrWhiteSpace($id)) {
                throw "Verification failed: native reference to '$($record.TargetBookmark)' has no stable reference ID."
            }
        }
    }
    finally {
        Release-NativeReferenceRecords -Records $references
    }
}

$requestedInputFullPath = Get-AbsolutePath -Path $InputPath
if (-not (Test-Path -LiteralPath $requestedInputFullPath -PathType Leaf)) {
    throw "Input file does not exist: $requestedInputFullPath"
}
if ([IO.Path]::GetExtension($requestedInputFullPath).ToLowerInvariant() -ne '.docx') {
    throw 'Incremental editing requires an existing .docx file.'
}

if ($RestartWorkingCopy -and -not $WorkingCopy) {
    throw '-RestartWorkingCopy requires -WorkingCopy.'
}

$inputFullPath = $requestedInputFullPath
$workingFullPath = $null
$previousFullPath = $null
$legacyWorkingManifestFullPath = $null
$legacyPreviousManifestFullPath = $null
$deliveryOutputFullPath = $null

if ($WorkingCopy) {
    if (-not [string]::IsNullOrWhiteSpace($OutputPath)) {
        throw '-OutputPath is managed automatically when -WorkingCopy is enabled.'
    }
    $inputDirectory = [IO.Path]::GetDirectoryName($requestedInputFullPath)
    $requestedBaseName = [IO.Path]::GetFileNameWithoutExtension($requestedInputFullPath)
    # Build Chinese filename suffixes from code points so Windows PowerShell
    # 5.1 can parse this UTF-8 script even when its legacy code page is active.
    $currentSuffix = '_' + [char]0x5F53 + [char]0x524D + [char]0x7248
    $previousSuffix = '_' + [char]0x4E0A + [char]0x4E00 + [char]0x7248
    $baseName = $requestedBaseName
    $requestedKind = 'original'

    if ($requestedBaseName.EndsWith($currentSuffix, [StringComparison]::OrdinalIgnoreCase)) {
        $baseName = $requestedBaseName.Substring(0, $requestedBaseName.Length - $currentSuffix.Length)
        $requestedKind = 'current'
    }
    elseif ($requestedBaseName.EndsWith($previousSuffix, [StringComparison]::OrdinalIgnoreCase)) {
        $baseName = $requestedBaseName.Substring(0, $requestedBaseName.Length - $previousSuffix.Length)
        $requestedKind = 'previous'
    }

    if ([string]::IsNullOrWhiteSpace($baseName)) {
        throw 'The base document name cannot be empty before a managed version suffix.'
    }

    $originalFullPath = Join-Path $inputDirectory ($baseName + '.docx')
    $workingFullPath = Join-Path $inputDirectory ($baseName + $currentSuffix + '.docx')
    $previousFullPath = Join-Path $inputDirectory ($baseName + $previousSuffix + '.docx')
    $legacyWorkingManifestFullPath = Join-Path $inputDirectory ($baseName + $currentSuffix + '.mathtype.json')
    $legacyPreviousManifestFullPath = Join-Path $inputDirectory ($baseName + $previousSuffix + '.mathtype.json')

    if ($RestartWorkingCopy) {
        if ($requestedKind -eq 'original') {
            $inputFullPath = $requestedInputFullPath
        }
        elseif (Test-Path -LiteralPath $originalFullPath -PathType Leaf) {
            $inputFullPath = $originalFullPath
        }
        else {
            throw "Cannot restart the working copy because the original document does not exist: $originalFullPath"
        }
    }
    elseif ($requestedKind -eq 'original' -and (Test-Path -LiteralPath $workingFullPath -PathType Leaf)) {
        # Calling the same original path again continues from the latest current
        # version, so Codex does not need to track a changing input filename.
        $inputFullPath = $workingFullPath
    }
    else {
        # Supplying the current version continues normally. Supplying the
        # previous version intentionally restores it and rotates the old current.
        $inputFullPath = $requestedInputFullPath
    }

    $token = ([Guid]::NewGuid().ToString('N'))
    $outputFullPath = Join-Path $inputDirectory ('.' + $baseName + '_processing_' + $token + '.docx')
    $deliveryOutputFullPath = $workingFullPath
}
else {
    if ([string]::IsNullOrWhiteSpace($OutputPath)) {
        $inputDirectory = [IO.Path]::GetDirectoryName($inputFullPath)
        $inputBaseName = [IO.Path]::GetFileNameWithoutExtension($inputFullPath)
        $OutputPath = Join-Path $inputDirectory ($inputBaseName + '-edited.docx')
    }
    $outputFullPath = Get-AbsolutePath -Path $OutputPath
    if ($inputFullPath -eq $outputFullPath) {
        throw 'InputPath and OutputPath must be different so the original document remains recoverable.'
    }
    if ([IO.Path]::GetExtension($outputFullPath).ToLowerInvariant() -ne '.docx') {
        throw 'OutputPath must end in .docx.'
    }

    $deliveryOutputFullPath = $outputFullPath
}

$operations = @()
$parsedOperations = $null
if (-not [string]::IsNullOrWhiteSpace($OperationsJson)) {
    $parsedOperations = $OperationsJson | ConvertFrom-Json
}

if ($null -ne $parsedOperations) {
    if ($parsedOperations.PSObject.Properties.Name -contains 'operations') {
        $operations = @($parsedOperations.operations)
    }
    else {
        $operations = @($parsedOperations)
    }
}
elseif (-not $InventoryOnly) {
    throw 'Provide -OperationsJson for editing, or use -InventoryOnly to assign IDs and return a manifest.'
}

$outputDirectory = [IO.Path]::GetDirectoryName($outputFullPath)
if (-not [string]::IsNullOrWhiteSpace($outputDirectory) -and -not (Test-Path -LiteralPath $outputDirectory)) {
    [void](New-Item -ItemType Directory -Path $outputDirectory -Force)
}
if (-not [string]::IsNullOrWhiteSpace($TracePath)) {
    $script:TraceFullPath = Get-AbsolutePath -Path $TracePath
    $traceDirectory = [IO.Path]::GetDirectoryName($script:TraceFullPath)
    if (-not [string]::IsNullOrWhiteSpace($traceDirectory) -and -not (Test-Path -LiteralPath $traceDirectory)) {
        [void](New-Item -ItemType Directory -Path $traceDirectory -Force)
    }
    Set-Content -LiteralPath $script:TraceFullPath -Value ("{0:o} Trace started." -f [DateTime]::Now) -Encoding UTF8
}
[IO.File]::Copy($inputFullPath, $outputFullPath, $true)

$word = $null
$document = $null
$normalTemplate = $null
$completed = $false
$sourceManagedRevision = 0
$ownsWordApplication = $null -eq $WordApplication
try {
    $word = if ($ownsWordApplication) { New-Object -ComObject Word.Application } else { $WordApplication }
    $word.Visible = [bool]$Visible
    $word.DisplayAlerts = 0
    $document = $word.Documents.Open($outputFullPath, $false, $false)
    $document.Activate()

    if ($WorkingCopy -and [StringComparer]::OrdinalIgnoreCase.Equals($inputFullPath, $workingFullPath)) {
        # A current copy produced by an older release had no embedded revision
        # marker. Treat it as an already committed first revision.
        $sourceManagedRevision = 1
    }
    $sourceManifest = Get-EmbeddedMathTypeManifest -Document $document
    if ($null -ne $sourceManifest -and $sourceManifest.PSObject.Properties.Name -contains 'managed_revision') {
        try {
            $sourceManagedRevision = [Math]::Max(0, [int]$sourceManifest.managed_revision)
        }
        catch {
            $sourceManagedRevision = 0
        }
    }

    $initialCount = Get-MathTypeObjectCount -Document $document
    if ($initialCount -eq 0) {
        Write-Warning 'The source document contains no existing MathType OLE formulas; insert operations can still add them.'
    }

    Ensure-FormulaIds -Document $document
    $expectedCount = $initialCount
    $operationNumber = 0
    $conversionBatch = $null
    try {
        $conversionBatch = New-MathTypeConversionBatch -Word $word -Document $document -Operations $operations
        foreach ($operation in $operations) {
            $operationNumber++
            $operationName = [string](Get-PropertyValue -Object $operation -Name 'operation' -Default 'unknown')
            if (-not $ManifestStdout) { Write-Host "Operation $operationNumber/$($operations.Count): $operationName" }
            Write-EditTrace "Operation $operationNumber/$($operations.Count) started: $operationName"
            try {
                $expectedCount += Invoke-EditOperation -Word $word -Document $document -Operation $operation -ConversionBatch $conversionBatch -OperationIndex $operationNumber
                if (-not $ManifestStdout) { Write-Host "Operation $operationNumber completed." }
                Write-EditTrace "Operation $operationNumber completed."
            }
            catch {
                throw "Operation $operationNumber failed: $($_.Exception.Message)"
            }
        }
    }
    finally { Close-MathTypeConversionBatch -Batch $conversionBatch }

    [void]$document.Fields.Update()
    Ensure-FormulaIds -Document $document
    Ensure-ReferenceIds -Document $document
    [void]$document.Fields.Update()

    if (-not $SkipVerification) {
        Test-EditedMathTypeDocument -Document $document -ExpectedObjectCount $expectedCount
    }

    $nextManagedRevision = $sourceManagedRevision
    if ($WorkingCopy -and $operations.Count -gt 0) {
        $nextManagedRevision = [Math]::Max(1, $sourceManagedRevision + 1)
    }
    $manifest = New-MathTypeManifest `
        -Document $document `
        -DocumentPath $deliveryOutputFullPath `
        -ManagedRevision $nextManagedRevision
    Set-EmbeddedMathTypeManifest -Document $document -Manifest $manifest
    $document.Save()
    $completed = $true
}
finally {
    if ($null -ne $document) {
        try {
            if (-not $completed) {
                $document.Saved = $true
            }
            $document.Close()
        }
        catch {
        }
        Release-ComObject $document
    }
    if ($null -ne $word) {
        try {
            $normalTemplate = $word.NormalTemplate
            if ($null -ne $normalTemplate) {
                $normalTemplate.Saved = $true
            }
        }
        catch {
        }
        if ($ownsWordApplication) {
            try { $word.Quit() } catch {}
        }
        Release-ComObject $normalTemplate
        if ($ownsWordApplication) { Release-ComObject $word }
    }
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()

    if ($WorkingCopy -and -not $completed) {
        if (Test-Path -LiteralPath $outputFullPath -PathType Leaf) {
            try { [IO.File]::Delete($outputFullPath) } catch {}
        }
    }
}

if ($WorkingCopy) {
    $hadWorkingDocument = Test-Path -LiteralPath $workingFullPath -PathType Leaf
    $shouldRotatePrevious = $hadWorkingDocument -and $sourceManagedRevision -ge 1 -and $operations.Count -gt 0
    if ($shouldRotatePrevious) {
        [IO.File]::Copy($workingFullPath, $previousFullPath, $true)
    }

    Publish-CompletedFile -TemporaryPath $outputFullPath -DestinationPath $workingFullPath
    foreach ($legacyManifest in @($legacyWorkingManifestFullPath, $legacyPreviousManifestFullPath)) {
        if (-not [string]::IsNullOrWhiteSpace($legacyManifest) -and (Test-Path -LiteralPath $legacyManifest -PathType Leaf)) {
            try { [IO.File]::Delete($legacyManifest) } catch {}
        }
    }

    if (-not $ManifestStdout) {
        Write-Output "Current: $workingFullPath"
        if ($shouldRotatePrevious) {
            Write-Output "Previous: $previousFullPath"
        }
    }
}
elseif (-not $ManifestStdout) {
    Write-Output "Created: $deliveryOutputFullPath"
}
if ($ManifestStdout) {
    $manifest | ConvertTo-Json -Depth 12 -Compress
}
else {
    Write-Output 'Manifest: embedded in DOCX'
    Write-Output "MathType formulas: $($manifest.formula_count)"
    Write-Output "Native references: $($manifest.reference_count)"
}
