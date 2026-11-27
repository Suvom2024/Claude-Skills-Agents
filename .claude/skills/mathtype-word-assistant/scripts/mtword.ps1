[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [ValidateSet('check', 'create', 'inspect', 'inventory', 'edit', 'export', 'version', 'help')]
    [string]$Command = 'help',

    [string]$InputPath,
    [string]$OutputPath,
    [string]$OutputJson,
    [string]$OutputText,

    [switch]$SourceStdin,
    [switch]$OperationsStdin,
    [switch]$DirectOutput,
    [switch]$RestartWorkingCopy,
    [switch]$Visible,
    [switch]$SkipVerification,
    [switch]$Deep,
    [switch]$Json,
    [switch]$NoService
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$script:Version = '1.3.3'
$internalRoot = Join-Path $PSScriptRoot 'internal'
$serviceScript = Join-Path $PSScriptRoot 'word_service.ps1'
$hashProvider = [Security.Cryptography.SHA256]::Create()
try {
    $rootHash = [BitConverter]::ToString(
        $hashProvider.ComputeHash([Text.Encoding]::UTF8.GetBytes([IO.Path]::GetFullPath($PSScriptRoot)))
    ).Replace('-', '').Substring(0, 10)
}
finally { $hashProvider.Dispose() }
$servicePipeName = ('mathtype-word-assistant-' + $env:USERNAME + '-v133-' + $rootHash) -replace '[^A-Za-z0-9_.-]', '_'

function Read-Utf8StandardInput {
    $stream = $null
    $buffer = $null
    try {
        $stream = [Console]::OpenStandardInput()
        $buffer = New-Object IO.MemoryStream
        $stream.CopyTo($buffer)
        $utf8 = New-Object Text.UTF8Encoding($false, $true)
        return $utf8.GetString($buffer.ToArray())
    }
    finally {
        if ($null -ne $buffer) { $buffer.Dispose() }
    }
}

function Require-Value {
    param(
        [Parameter(Mandatory = $true)][string]$Name,
        [AllowEmptyString()][string]$Value
    )

    if ([string]::IsNullOrWhiteSpace($Value)) {
        throw "Command '$Command' requires -$Name."
    }
}

function Resolve-InspectionPath {
    param([Parameter(Mandatory = $true)][string]$Path)

    $fullPath = [IO.Path]::GetFullPath($Path)
    $baseName = [IO.Path]::GetFileNameWithoutExtension($fullPath)
    $currentSuffix = '_' + [char]0x5F53 + [char]0x524D + [char]0x7248
    $previousSuffix = '_' + [char]0x4E0A + [char]0x4E00 + [char]0x7248
    if (-not $baseName.EndsWith($currentSuffix, [StringComparison]::OrdinalIgnoreCase) -and
        -not $baseName.EndsWith($previousSuffix, [StringComparison]::OrdinalIgnoreCase)) {
        $currentPath = Join-Path ([IO.Path]::GetDirectoryName($fullPath)) ($baseName + $currentSuffix + '.docx')
        if (Test-Path -LiteralPath $currentPath -PathType Leaf) {
            return $currentPath
        }
    }
    return $fullPath
}

function ConvertTo-Base64Utf8 {
    param([AllowEmptyString()][string]$Value)
    return [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($Value))
}

function New-ServiceConnection {
    param([int]$TimeoutMilliseconds)

    $client = $null
    try {
        $client = New-Object IO.Pipes.NamedPipeClientStream(
            '.',
            $servicePipeName,
            [IO.Pipes.PipeDirection]::InOut,
            [IO.Pipes.PipeOptions]::None
        )
        $client.Connect($TimeoutMilliseconds)
        return $client
    }
    catch {
        if ($null -ne $client) { $client.Dispose() }
        return $null
    }
}

function Invoke-WordServiceRequest {
    param([Parameter(Mandatory = $true)]$Request)

    if ($NoService -or $Visible) {
        return [pscustomobject]@{ Used = $false; Payload = $null }
    }

    $client = New-ServiceConnection -TimeoutMilliseconds 1200
    if ($null -eq $client) {
        $serviceProcess = $null
        try {
            $powerShellExe = (Get-Command powershell.exe -ErrorAction Stop).Source
            $argumentList = @(
                '-NoProfile',
                '-ExecutionPolicy', 'Bypass',
                '-File', ('"' + $serviceScript + '"'),
                '-PipeName', $servicePipeName,
                '-IdleSeconds', '300'
            )
            $serviceProcess = Start-Process -FilePath $powerShellExe -ArgumentList $argumentList -WindowStyle Hidden -PassThru
        }
        catch {
            return [pscustomobject]@{ Used = $false; Payload = $null }
        }

        for ($attempt = 1; $attempt -le 12 -and $null -eq $client; $attempt++) {
            Start-Sleep -Milliseconds 100
            $client = New-ServiceConnection -TimeoutMilliseconds 250
            if ($null -eq $client -and $null -ne $serviceProcess -and $serviceProcess.HasExited) { break }
        }
        if ($null -eq $client) {
            return [pscustomobject]@{ Used = $false; Payload = $null }
        }
    }

    $reader = $null
    $writer = $null
    try {
        $utf8 = New-Object Text.UTF8Encoding($false)
        $reader = New-Object IO.StreamReader($client, $utf8, $false, 4096, $true)
        $writer = New-Object IO.StreamWriter($client, $utf8, 4096, $true)
        $writer.AutoFlush = $true
        $writer.WriteLine(($Request | ConvertTo-Json -Compress -Depth 8))
        $responseLine = $reader.ReadLine()
        if ([string]::IsNullOrWhiteSpace($responseLine)) {
            throw 'The Word service closed the connection without a response. The request was not repeated automatically.'
        }
        $response = $responseLine | ConvertFrom-Json
        if (-not [bool]$response.ok) { throw [string]$response.error }
        return [pscustomobject]@{ Used = $true; Payload = [string]$response.payload }
    }
    finally {
        if ($null -ne $writer) { $writer.Dispose() }
        if ($null -ne $reader) { $reader.Dispose() }
        $client.Dispose()
    }
}

function Show-MtWordHelp {
    @'
MathType Word Assistant command wrapper

Usage:
  mtword.ps1 check [-Deep] [-Json]
  <UTF-8 text> | mtword.ps1 create -SourceStdin -OutputPath <docx> [-Json]
  mtword.ps1 create -InputPath <docx> [-OutputPath <docx>] [-Json]
  mtword.ps1 inspect -InputPath <docx> [-Json]
  mtword.ps1 inventory -InputPath <docx> [-DirectOutput -OutputPath <docx>] [-Json]
  <UTF-8 json> | mtword.ps1 edit -InputPath <docx> -OperationsStdin [-DirectOutput -OutputPath <docx>] [-Json]
  mtword.ps1 export -InputPath <docx> [-OutputPath <docx>] [-OutputJson <json>] [-OutputText <txt>]
  mtword.ps1 version

Editing preserves the original document by default. Use -DirectOutput only when
a separately named output is required. A hidden Word service starts on demand,
closes each document after use, and exits after five idle minutes. Use
-NoService only for troubleshooting direct mode.
'@
}

function Write-Stderr {
    param([AllowEmptyString()][string]$Text)
    [Console]::Error.WriteLine($Text)
}

function Test-AdvisoryCheck {
    param([Parameter(Mandatory = $true)]$Check)
    return ($Check.PSObject.Properties.Name -contains 'advisory') -and [bool]$Check.advisory
}

function Get-CheckDisplayName {
    param([Parameter(Mandatory = $true)][string]$Name)

    switch ($Name) {
        'windows' { return 'Windows' }
        'word_com' { return 'Microsoft Word desktop COM' }
        'mathtype_ole' { return 'MathType 7 OLE' }
        'word_startup' { return 'Word startup' }
        'mathtype_word_integration' { return 'MathType Word add-in/macros' }
        default { return $Name }
    }
}

function Test-EnvironmentRelatedError {
    param([Parameter(Mandatory = $true)][string]$Message)

    $patterns = @(
        'Word\.Application',
        'Equation\.DSMT4',
        '\bCOM\b',
        '\bOLE\b',
        '\bmacro\b',
        '\btemplate\b',
        '\bVBA\b',
        'MTPlaceRef',
        'MTReference',
        'Toggle TeX',
        'Word could not',
        'could not be started',
        'MathType (did not|macro|OLE|Word|TeX|reference|template|tab)'
    )
    foreach ($pattern in $patterns) {
        if ($Message -match ('(?i)' + $pattern)) { return $true }
    }
    return $false
}

function Write-EnvironmentSummaryToError {
    param([Parameter(Mandatory = $true)]$Result)

    Write-Stderr ''
    Write-Stderr 'Environment check:'
    foreach ($check in $Result.checks) {
        $label = if ([bool]$check.ok) { 'OK' } elseif (Test-AdvisoryCheck -Check $check) { 'WARN' } else { 'MISSING' }
        Write-Stderr (('[{0}] {1}: {2}' -f $label, (Get-CheckDisplayName -Name ([string]$check.name)), [string]$check.detail))
        if (-not [bool]$check.ok -and -not [string]::IsNullOrWhiteSpace([string]$check.action)) {
            Write-Stderr ('    Next action: ' + [string]$check.action)
        }
    }
}

function Write-FriendlyRuntimeFailure {
    param([Parameter(Mandatory = $true)]$ErrorRecord)

    $message = [string]$ErrorRecord.Exception.Message
    Write-Stderr ''
    Write-Stderr 'MathType Word Assistant could not finish this task.'
    Write-Stderr ('Reason: ' + $message)

    if ($message -match '(?i)0 bytes|empty output placeholder|not a valid Word package|not fully synced') {
        Write-Stderr 'Next action: if the user wants a new document, use create -SourceStdin -OutputPath with that same .docx path. If the user wants to edit existing content, ask for a non-empty valid .docx.'
        return
    }

    if (Test-EnvironmentRelatedError -Message $message) {
        try {
            $checker = Join-Path $PSScriptRoot 'check_environment.ps1'
            $environmentJson = & $checker -Deep -Json
            $environment = $environmentJson | ConvertFrom-Json
            Write-EnvironmentSummaryToError -Result $environment
        }
        catch {
            Write-Stderr ''
            Write-Stderr ('Environment check could not complete: ' + $_.Exception.Message)
            Write-Stderr 'Next action: open Word once, confirm the MathType tab works, then retry the document task.'
        }
    }
    else {
        Write-Stderr 'Next action: check the requested file path, formula id, equation number, or edit instruction, then retry.'
    }
}

try {
switch ($Command) {
    'help' {
        Show-MtWordHelp
        break
    }

    'version' {
        Write-Output $script:Version
        break
    }

    'check' {
        $checker = Join-Path $PSScriptRoot 'check_environment.ps1'
        & $checker -Deep:$Deep -Json:$Json
        break
    }

    'create' {
        if ($SourceStdin -and -not [string]::IsNullOrWhiteSpace($InputPath)) {
            throw 'Provide source through either -InputPath or -SourceStdin, not both.'
        }
        if (-not $SourceStdin) {
            Require-Value -Name 'InputPath' -Value $InputPath
        }
        $sourceText = $null
        $parameters = @{
            Visible = [bool]$Visible
            SkipVerification = [bool]$SkipVerification
            ManifestStdout = [bool]$Json
        }
        if ($SourceStdin) {
            $sourceText = Read-Utf8StandardInput
            $parameters.SourceText = $sourceText
        }
        else {
            $parameters.InputPath = $InputPath
        }
        if (-not [string]::IsNullOrWhiteSpace($OutputPath)) {
            $parameters.OutputPath = $OutputPath
        }

        $request = [ordered]@{
            command = 'create'
            source_stdin = [bool]$SourceStdin
            source_base64 = if ($SourceStdin) { ConvertTo-Base64Utf8 $sourceText } else { '' }
            input_path = if ($SourceStdin) { '' } else { [IO.Path]::GetFullPath($InputPath) }
            output_path = if ([string]::IsNullOrWhiteSpace($OutputPath)) { '' } else { [IO.Path]::GetFullPath($OutputPath) }
            skip_verification = [bool]$SkipVerification
            json = [bool]$Json
        }
        $serviceResult = Invoke-WordServiceRequest -Request $request
        if ($serviceResult.Used) {
            Write-Output $serviceResult.Payload
            break
        }
        & (Join-Path $internalRoot 'convert_to_mathtype.ps1') @parameters
        break
    }

    'inspect' {
        Require-Value -Name 'InputPath' -Value $InputPath
        $inspectionPath = Resolve-InspectionPath -Path $InputPath
        & (Join-Path $PSScriptRoot 'read_embedded_manifest.ps1') -InputPath $inspectionPath -Pretty:(-not $Json)
        break
    }

    'inventory' {
        Require-Value -Name 'InputPath' -Value $InputPath
        if ($DirectOutput -and $RestartWorkingCopy) {
            throw '-RestartWorkingCopy cannot be combined with -DirectOutput.'
        }

        $parameters = @{
            InputPath = $InputPath
            InventoryOnly = $true
            Visible = [bool]$Visible
            SkipVerification = [bool]$SkipVerification
            ManifestStdout = [bool]$Json
        }
        if ($DirectOutput) {
            if (-not [string]::IsNullOrWhiteSpace($OutputPath)) {
                $parameters.OutputPath = $OutputPath
            }
        }
        else {
            if (-not [string]::IsNullOrWhiteSpace($OutputPath)) {
                throw 'Managed inventory names its output automatically. Use -DirectOutput for an explicit path.'
            }
            $parameters.WorkingCopy = $true
            $parameters.RestartWorkingCopy = [bool]$RestartWorkingCopy
        }

        $request = [ordered]@{
            command = 'inventory'
            input_path = [IO.Path]::GetFullPath($InputPath)
            output_path = if ([string]::IsNullOrWhiteSpace($OutputPath)) { '' } else { [IO.Path]::GetFullPath($OutputPath) }
            direct_output = [bool]$DirectOutput
            restart_working_copy = [bool]$RestartWorkingCopy
            skip_verification = [bool]$SkipVerification
            json = [bool]$Json
        }
        $serviceResult = Invoke-WordServiceRequest -Request $request
        if ($serviceResult.Used) {
            Write-Output $serviceResult.Payload
            break
        }
        & (Join-Path $internalRoot 'edit_mathtype_document.ps1') @parameters
        break
    }

    'edit' {
        Require-Value -Name 'InputPath' -Value $InputPath
        if (-not $OperationsStdin) {
            throw "Command 'edit' requires -OperationsStdin. Operations JSON is accepted only through UTF-8 standard input."
        }
        if ($DirectOutput -and $RestartWorkingCopy) {
            throw '-RestartWorkingCopy cannot be combined with -DirectOutput.'
        }

        $operationsJson = $null
        $parameters = @{
            InputPath = $InputPath
            Visible = [bool]$Visible
            SkipVerification = [bool]$SkipVerification
            ManifestStdout = [bool]$Json
        }
        if ($OperationsStdin) {
            $operationsJson = Read-Utf8StandardInput
            $parameters.OperationsJson = $operationsJson
        }
        if ($DirectOutput) {
            if (-not [string]::IsNullOrWhiteSpace($OutputPath)) {
                $parameters.OutputPath = $OutputPath
            }
        }
        else {
            if (-not [string]::IsNullOrWhiteSpace($OutputPath)) {
                throw 'Managed editing names its outputs automatically. Use -DirectOutput for an explicit path.'
            }
            $parameters.WorkingCopy = $true
            $parameters.RestartWorkingCopy = [bool]$RestartWorkingCopy
        }

        $request = [ordered]@{
            command = 'edit'
            input_path = [IO.Path]::GetFullPath($InputPath)
            operations_base64 = ConvertTo-Base64Utf8 $operationsJson
            output_path = if ([string]::IsNullOrWhiteSpace($OutputPath)) { '' } else { [IO.Path]::GetFullPath($OutputPath) }
            direct_output = [bool]$DirectOutput
            restart_working_copy = [bool]$RestartWorkingCopy
            skip_verification = [bool]$SkipVerification
            json = [bool]$Json
        }
        $serviceResult = Invoke-WordServiceRequest -Request $request
        if ($serviceResult.Used) {
            Write-Output $serviceResult.Payload
            break
        }
        & (Join-Path $internalRoot 'edit_mathtype_document.ps1') @parameters
        break
    }

    'export' {
        Require-Value -Name 'InputPath' -Value $InputPath
        $parameters = @{
            InputPath = $InputPath
            Visible = [bool]$Visible
            SkipVerification = [bool]$SkipVerification
        }
        if (-not [string]::IsNullOrWhiteSpace($OutputPath)) {
            $parameters.OutputDocx = $OutputPath
        }
        if (-not [string]::IsNullOrWhiteSpace($OutputJson)) {
            $parameters.OutputJson = $OutputJson
        }
        if (-not [string]::IsNullOrWhiteSpace($OutputText)) {
            $parameters.OutputText = $OutputText
        }
        & (Join-Path $internalRoot 'export_mathtype_source.ps1') @parameters
        break
    }

}
}
catch {
    Write-FriendlyRuntimeFailure -ErrorRecord $_
    exit 1
}
