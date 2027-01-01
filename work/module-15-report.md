# Module 15 Completion Report

## Script Metadata
- Filename: `tools\validate_instructions.ps1`
- Language: PowerShell
- Purpose: Processes one or more `.agent.md` instruction files, checking each for non-empty content, exactly one top-level heading, and body content after the title. Reports a pass/fail row per file; semantic SRP review is documented separately in `bulk-file-processing-results.md`.

## Script Contents
```powershell
param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string[]]$Files
)

$results = @()

foreach ($filePath in $Files) {
    $file = Get-Item -LiteralPath $filePath -ErrorAction Stop
    if ($file.PSIsContainer) {
        throw "Expected an instruction file, but received a directory: $filePath"
    }
    if ($file.Name -notlike '*.agent.md') {
        throw "Expected a .agent.md instruction file: $filePath"
    }

    $content = Get-Content -LiteralPath $file.FullName -Raw -Encoding UTF8
    $lines = @($content -split "\r?\n")
    $headings = @(
        [regex]::Matches($content, '(?m)^# .+\S.*$') |
            ForEach-Object { $_.Value.TrimEnd([char]13) }
    )
    $titleIndex = -1
    for ($index = 0; $index -lt $lines.Count; $index++) {
        if ($lines[$index] -match '^# .+') {
            $titleIndex = $index
            break
        }
    }

    $hasBody = $false
    if ($titleIndex -ge 0) {
        for ($index = $titleIndex + 1; $index -lt $lines.Count; $index++) {
            if (-not [string]::IsNullOrWhiteSpace($lines[$index]) -and
                $lines[$index] -notmatch '^#') {
                $hasBody = $true
                break
            }
        }
    }

    $isNonempty = -not [string]::IsNullOrWhiteSpace($content)
    $hasSingleTitle = $headings.Count -eq 1
    $results += [pscustomobject]@{
        File = $file.Name
        Title = if ($hasSingleTitle) { $headings[0].Substring(2).Trim() } else { '(invalid or ambiguous)' }
        NonEmpty = $isNonempty
        TopLevelHeadings = $headings.Count
        BodyAfterTitle = $hasBody
        Result = if ($isNonempty -and $hasSingleTitle -and $hasBody) { 'PASS' } else { 'FAIL' }
    }
}

$results |
    Format-Table -Property File, Title, NonEmpty, TopLevelHeadings, BodyAfterTitle, Result -AutoSize |
    Out-String -Width 240 |
    Write-Output

if (@($results | Where-Object { $_.Result -ne 'PASS' }).Count -gt 0) {
    exit 1
}
```

## Parameters
| Parameter | Description | Default |
|-----------|-------------|---------|
| `-Files` | One or more paths to `.agent.md` files to validate; required. | None |

## Test Run Output
Command:
```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "& '.\tools\validate_instructions.ps1' -Files @('instructions\main.agent.md','instructions\use-jql-constructor.agent.md')"
```

Output:
```text
File                         Title                NonEmpty TopLevelHeadings BodyAfterTitle Result
----                         -----                -------- ---------------- -------------- ------
main.agent.md                Instructions Catalog     True                1           True PASS
use-jql-constructor.agent.md JQL Constructor          True                1           True PASS
```
