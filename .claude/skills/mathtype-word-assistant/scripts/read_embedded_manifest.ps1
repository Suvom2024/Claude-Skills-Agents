[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [string]$InputPath,

    [switch]$Pretty
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$namespace = 'urn:mathtype-word-assistant:manifest:v1'
$fullPath = [IO.Path]::GetFullPath($InputPath)
if (-not (Test-Path -LiteralPath $fullPath -PathType Leaf)) {
    throw "DOCX file does not exist: $fullPath"
}
if ([IO.Path]::GetExtension($fullPath).ToLowerInvariant() -ne '.docx') {
    throw 'Embedded manifest inspection requires a .docx file.'
}
$fileInfo = Get-Item -LiteralPath $fullPath
if ($fileInfo.Length -eq 0) {
    throw "The DOCX is 0 bytes. Treat it as an empty output placeholder when creating a new document with create -SourceStdin -OutputPath, but it has no existing content to inspect or incrementally edit."
}

Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$fileStream = $null
$archive = $null
$manifestJson = $null
try {
    $fileStream = New-Object IO.FileStream($fullPath, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::ReadWrite)
    $archive = New-Object IO.Compression.ZipArchive($fileStream, [IO.Compression.ZipArchiveMode]::Read, $false)
    foreach ($entry in $archive.Entries) {
        if ($entry.FullName -notmatch '^customXml/item\d+\.xml$') { continue }
        $entryStream = $null
        $reader = $null
        try {
            $entryStream = $entry.Open()
            $reader = New-Object IO.StreamReader($entryStream, [Text.Encoding]::UTF8, $true)
            $xmlText = $reader.ReadToEnd()
            try { [xml]$xml = $xmlText } catch { continue }
            if ($xml.DocumentElement.NamespaceURI -ne $namespace -or $xml.DocumentElement.LocalName -ne 'manifest') { continue }
            if ($xml.DocumentElement.GetAttribute('encoding') -ne 'base64-utf8') {
                throw 'The embedded MathType manifest uses an unsupported encoding.'
            }
            $manifestJson = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($xml.DocumentElement.InnerText.Trim()))
            break
        }
        finally {
            if ($null -ne $reader) { $reader.Dispose() }
            elseif ($null -ne $entryStream) { $entryStream.Dispose() }
        }
    }
}
catch [IO.InvalidDataException] {
    throw "The DOCX is not a valid Word package or is not fully synced yet: $fullPath. If this is a new-document placeholder, create the document with create -SourceStdin -OutputPath. If it should contain existing content, wait for sync or provide a valid non-empty .docx."
}
finally {
    if ($null -ne $archive) { $archive.Dispose() }
    if ($null -ne $fileStream) { $fileStream.Dispose() }
}

if ([string]::IsNullOrWhiteSpace($manifestJson)) {
    throw 'This DOCX does not contain an embedded MathType manifest. Run inventory once to initialize it.'
}

$manifest = $manifestJson | ConvertFrom-Json
if ($manifest.PSObject.Properties.Name -contains 'document') {
    $manifest.document = $fullPath
}
if ($Pretty) {
    $manifest | ConvertTo-Json -Depth 12
}
else {
    $manifest | ConvertTo-Json -Depth 12 -Compress
}
