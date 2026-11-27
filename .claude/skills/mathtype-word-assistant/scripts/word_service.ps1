[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$PipeName,

    [ValidateRange(30, 3600)]
    [int]$IdleSeconds = 300
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$internalRoot = Join-Path $PSScriptRoot 'internal'
$script:Word = $null

function Release-ComObject {
    param($Value)
    if ($null -ne $Value -and [Runtime.InteropServices.Marshal]::IsComObject($Value)) {
        try { [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($Value) } catch {}
    }
}

function Stop-ServiceWord {
    if ($null -eq $script:Word) { return }
    try {
        while ($script:Word.Documents.Count -gt 0) {
            $document = $null
            try {
                $document = $script:Word.Documents.Item(1)
                $document.Saved = $true
                $document.Close()
            }
            catch {}
            finally { Release-ComObject $document }
        }
    }
    catch {}
    try { $script:Word.NormalTemplate.Saved = $true } catch {}
    try { $script:Word.Quit() } catch {}
    Release-ComObject $script:Word
    $script:Word = $null
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}

function Get-ServiceWord {
    if ($null -eq $script:Word) {
        $script:Word = New-Object -ComObject Word.Application
        $script:Word.Visible = $false
        $script:Word.DisplayAlerts = 0
    }
    return $script:Word
}

function Get-RequestValue {
    param($Request, [string]$Name, $Default = $null)
    if ($Request.PSObject.Properties.Name -contains $Name) { return $Request.$Name }
    return $Default
}

function Convert-Base64Utf8 {
    param([string]$Value)
    if ([string]::IsNullOrWhiteSpace($Value)) { return '' }
    return [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($Value))
}

function Invoke-ServiceRequest {
    param([Parameter(Mandatory = $true)]$Request)

    $command = ([string](Get-RequestValue -Request $Request -Name 'command' -Default '')).ToLowerInvariant()
    $word = Get-ServiceWord
    switch ($command) {
        'create' {
            $parameters = @{
                WordApplication = $word
                Visible = $false
                SkipVerification = [bool](Get-RequestValue $Request 'skip_verification' $false)
                ManifestStdout = [bool](Get-RequestValue $Request 'json' $false)
            }
            $sourceBase64 = [string](Get-RequestValue $Request 'source_base64' '')
            if ([bool](Get-RequestValue $Request 'source_stdin' $false)) {
                $parameters.SourceText = Convert-Base64Utf8 $sourceBase64
            }
            else {
                $parameters.InputPath = [string](Get-RequestValue $Request 'input_path' '')
            }
            $outputPath = [string](Get-RequestValue $Request 'output_path' '')
            if (-not [string]::IsNullOrWhiteSpace($outputPath)) { $parameters.OutputPath = $outputPath }
            return @(& (Join-Path $internalRoot 'convert_to_mathtype.ps1') @parameters)
        }
        'inventory' {
            $parameters = @{
                WordApplication = $word
                InputPath = [string](Get-RequestValue $Request 'input_path' '')
                InventoryOnly = $true
                Visible = $false
                SkipVerification = [bool](Get-RequestValue $Request 'skip_verification' $false)
                ManifestStdout = [bool](Get-RequestValue $Request 'json' $false)
            }
            if ([bool](Get-RequestValue $Request 'direct_output' $false)) {
                $outputPath = [string](Get-RequestValue $Request 'output_path' '')
                if (-not [string]::IsNullOrWhiteSpace($outputPath)) { $parameters.OutputPath = $outputPath }
            }
            else {
                $parameters.WorkingCopy = $true
                $parameters.RestartWorkingCopy = [bool](Get-RequestValue $Request 'restart_working_copy' $false)
            }
            return @(& (Join-Path $internalRoot 'edit_mathtype_document.ps1') @parameters)
        }
        'edit' {
            $parameters = @{
                WordApplication = $word
                InputPath = [string](Get-RequestValue $Request 'input_path' '')
                OperationsJson = Convert-Base64Utf8 ([string](Get-RequestValue $Request 'operations_base64' ''))
                Visible = $false
                SkipVerification = [bool](Get-RequestValue $Request 'skip_verification' $false)
                ManifestStdout = [bool](Get-RequestValue $Request 'json' $false)
            }
            if ([bool](Get-RequestValue $Request 'direct_output' $false)) {
                $outputPath = [string](Get-RequestValue $Request 'output_path' '')
                if (-not [string]::IsNullOrWhiteSpace($outputPath)) { $parameters.OutputPath = $outputPath }
            }
            else {
                $parameters.WorkingCopy = $true
                $parameters.RestartWorkingCopy = [bool](Get-RequestValue $Request 'restart_working_copy' $false)
            }
            return @(& (Join-Path $internalRoot 'edit_mathtype_document.ps1') @parameters)
        }
        default { throw "Unsupported service command '$command'." }
    }
}

try {
    while ($true) {
        $server = $null
        $reader = $null
        $writer = $null
        $waitResult = $null
        try {
            $server = New-Object IO.Pipes.NamedPipeServerStream(
                $PipeName,
                [IO.Pipes.PipeDirection]::InOut,
                1,
                [IO.Pipes.PipeTransmissionMode]::Byte,
                [IO.Pipes.PipeOptions]::Asynchronous
            )
            $waitResult = $server.BeginWaitForConnection($null, $null)
            if (-not $waitResult.AsyncWaitHandle.WaitOne($IdleSeconds * 1000)) { break }
            $server.EndWaitForConnection($waitResult)

            $utf8 = New-Object Text.UTF8Encoding($false)
            $reader = New-Object IO.StreamReader($server, $utf8, $false, 4096, $true)
            $writer = New-Object IO.StreamWriter($server, $utf8, 4096, $true)
            $writer.AutoFlush = $true
            $requestLine = $reader.ReadLine()
            if ([string]::IsNullOrWhiteSpace($requestLine)) { throw 'The service received an empty request.' }

            try {
                $request = $requestLine | ConvertFrom-Json
                $result = @(Invoke-ServiceRequest -Request $request)
                $payload = ($result | ForEach-Object { [string]$_ }) -join [Environment]::NewLine
                $response = [ordered]@{ ok = $true; payload = $payload }
            }
            catch {
                $response = [ordered]@{ ok = $false; error = $_.Exception.Message }
                Stop-ServiceWord
            }
            $writer.WriteLine(($response | ConvertTo-Json -Compress -Depth 8))
        }
        finally {
            if ($null -ne $writer) { $writer.Dispose() }
            if ($null -ne $reader) { $reader.Dispose() }
            if ($null -ne $server) { $server.Dispose() }
            if ($null -ne $waitResult) {
                try { [void]$waitResult.AsyncWaitHandle.WaitOne(1000) } catch {}
                try { $waitResult.AsyncWaitHandle.Close() } catch {}
            }
        }
    }
}
finally {
    Stop-ServiceWord
}
