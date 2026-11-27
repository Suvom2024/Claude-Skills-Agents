[CmdletBinding()]
param(
    [switch]$Deep,
    [switch]$Json,
    [switch]$FailOnMissing
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Release-ComObject {
    param($Value)
    if ($null -ne $Value -and [Runtime.InteropServices.Marshal]::IsComObject($Value)) {
        try { [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($Value) } catch {}
    }
}

function Test-RegisteredClass {
    param([Parameter(Mandatory = $true)][string]$ClassName)

    foreach ($view in @([Microsoft.Win32.RegistryView]::Registry64, [Microsoft.Win32.RegistryView]::Registry32)) {
        $base = $null
        $key = $null
        try {
            $base = [Microsoft.Win32.RegistryKey]::OpenBaseKey([Microsoft.Win32.RegistryHive]::ClassesRoot, $view)
            $key = $base.OpenSubKey($ClassName + '\CLSID')
            if ($null -ne $key) { return $true }
        }
        catch {}
        finally {
            if ($null -ne $key) { $key.Dispose() }
            if ($null -ne $base) { $base.Dispose() }
        }
    }
    return $false
}

$isWindows = [Environment]::OSVersion.Platform -eq [PlatformID]::Win32NT
$wordRegistered = $false
$mathTypeRegistered = $false
if ($isWindows) {
    $wordRegistered = Test-RegisteredClass -ClassName 'Word.Application'
    $mathTypeRegistered = Test-RegisteredClass -ClassName 'Equation.DSMT4'
}

$wordStarted = $null
$wordVersion = $null
$wordBuild = $null
$wordPath = $null
$mathTypeIntegrationDetected = $null
$integrationNames = @()
$deepError = $null

if ($Deep -and $isWindows -and $wordRegistered) {
    $word = $null
    $document = $null
    try {
        $word = New-Object -ComObject Word.Application
        $word.Visible = $false
        $word.DisplayAlerts = 0
        $wordStarted = $true
        $wordVersion = [string]$word.Version
        $wordBuild = [string]$word.Build
        $wordPath = [string]$word.Path
        $document = $word.Documents.Add()

        $detected = [Collections.Generic.List[string]]::new()
        for ($index = 1; $index -le $word.AddIns.Count; $index++) {
            $addIn = $null
            try {
                $addIn = $word.AddIns.Item($index)
                $name = [string]$addIn.Name
                if ($name -match '(?i)MathType') { $detected.Add($name) }
            }
            finally { Release-ComObject $addIn }
        }
        for ($index = 1; $index -le $word.Templates.Count; $index++) {
            $template = $null
            try {
                $template = $word.Templates.Item($index)
                $name = [string]$template.Name
                if ($name -match '(?i)MathType') { $detected.Add($name) }
            }
            finally { Release-ComObject $template }
        }
        $integrationNames = @($detected | Select-Object -Unique)
        $mathTypeIntegrationDetected = $integrationNames.Count -gt 0
    }
    catch {
        $wordStarted = $false
        $deepError = $_.Exception.Message
    }
    finally {
        if ($null -ne $document) {
            try { $document.Close(0) } catch {}
        }
        if ($null -ne $word) {
            try { $word.Quit() } catch {}
        }
        Release-ComObject $document
        Release-ComObject $word
        [GC]::Collect()
        [GC]::WaitForPendingFinalizers()
    }
}

$supported = $isWindows -and $wordRegistered -and $mathTypeRegistered
if ($Deep -and $wordRegistered -and $wordStarted -eq $false) {
    $supported = $false
}

function New-CheckResult {
    param(
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)][bool]$Ok,
        [Parameter(Mandatory = $true)][string]$Detail,
        [Parameter(Mandatory = $true)][string]$Action,
        [switch]$Advisory
    )

    $result = [ordered]@{
        name = $Name
        ok = $Ok
        detail = $Detail
        action = $Action
    }
    if ($Advisory) { $result.advisory = $true }
    return $result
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

$checks = @(
    (New-CheckResult -Name 'windows' -Ok $isWindows `
        -Detail $(if ($isWindows) { [Environment]::OSVersion.VersionString } else { 'Windows is required.' }) `
        -Action $(if ($isWindows) { 'No action needed.' } else { 'Use this tool on a Windows PC.' })),
    (New-CheckResult -Name 'word_com' -Ok $wordRegistered `
        -Detail $(if ($wordRegistered) { 'Word.Application is registered.' } else { 'Desktop Microsoft Word COM registration is missing.' }) `
        -Action $(if ($wordRegistered) { 'No action needed.' } else { 'Install or repair the desktop version of Microsoft Word, then run install.cmd again.' })),
    (New-CheckResult -Name 'mathtype_ole' -Ok $mathTypeRegistered `
        -Detail $(if ($mathTypeRegistered) { 'Equation.DSMT4 is registered.' } else { 'MathType 7 OLE registration Equation.DSMT4 is missing.' }) `
        -Action $(if ($mathTypeRegistered) { 'No action needed.' } else { 'Install and activate MathType 7 desktop version. The Microsoft 365 store add-in alone is not enough.' }))
)

if ($Deep) {
    $checks += New-CheckResult -Name 'word_startup' -Ok ($wordStarted -eq $true) `
        -Detail $(if ($wordStarted -eq $true) { "Word $wordVersion build $wordBuild started successfully." } else { "Word could not be started: $deepError" }) `
        -Action $(if ($wordStarted -eq $true) { 'No action needed.' } else { 'Close all Word windows, start Word once manually, dismiss any first-run dialogs, then try the document task again.' })
    $checks += New-CheckResult -Name 'mathtype_word_integration' -Ok ($mathTypeIntegrationDetected -eq $true) -Advisory `
        -Detail $(if ($mathTypeIntegrationDetected -eq $true) { 'Detected: ' + ($integrationNames -join ', ') } else { 'No MathType-named Word add-in or template was detected. Macro execution still requires a real document test.' }) `
        -Action $(if ($mathTypeIntegrationDetected -eq $true) { 'No action needed.' } else { 'Open Word, confirm the MathType tab is available, and allow the MathType template/macros if Word asks.' })
}

$edition = if ($PSVersionTable.PSObject.Properties.Name -contains 'PSEdition') { [string]$PSVersionTable.PSEdition } else { 'Desktop' }
$result = [ordered]@{
    schema = 'codex-mathtype-environment/v1'
    supported = $supported
    support_level = if ($supported) { 'word-mathtype7-prerequisites-present' } else { 'requirements-missing' }
    powershell = [ordered]@{ version = [string]$PSVersionTable.PSVersion; edition = $edition }
    word = [ordered]@{ registered = $wordRegistered; started = $wordStarted; version = $wordVersion; build = $wordBuild; path = $wordPath }
    mathtype = [ordered]@{ ole_registered = $mathTypeRegistered; word_integration_detected = $mathTypeIntegrationDetected; integration_names = $integrationNames }
    checks = $checks
    notes = @(
        'Full automation requires Windows, desktop Microsoft Word, MathType 7, and enabled MathType Word macros.',
        'WPS Writer is not an execution host for the current scripts.',
        'The Microsoft 365 store add-in alone does not replace MathType 7 OLE registration.'
    )
}

if ($Json) {
    $result | ConvertTo-Json -Depth 7
}
else {
    Write-Output 'MathType Word Assistant environment check'
    foreach ($check in $checks) {
        $label = if ($check.ok) { 'OK' } elseif ($check.Contains('advisory') -and $check.advisory) { 'WARN' } else { 'MISSING' }
        Write-Output (('[{0}] {1}: {2}' -f $label, (Get-CheckDisplayName -Name $check.name), $check.detail))
        if (-not $check.ok) {
            Write-Output ('    Next action: ' + $check.action)
        }
    }
    if (-not $Deep) { Write-Output '[INFO] Deeper Word and MathType checks run automatically after an environment-related failure.' }
    $summary = if ($supported) { 'Result: prerequisites present.' } else { 'Result: required prerequisites are missing.' }
    Write-Output $summary
}

if ($FailOnMissing -and -not $supported) {
    $firstMissing = @($checks | Where-Object { -not $_.ok -and -not ($_.Contains('advisory') -and $_.advisory) } | Select-Object -First 1)
    if ($firstMissing.Count -gt 0) {
        throw ('The supported Word + MathType 7 prerequisites are not present. Next action: ' + $firstMissing[0].action)
    }
    throw 'The supported Word + MathType 7 prerequisites are not present.'
}
