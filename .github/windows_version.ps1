#Requires -Version 7.3
# Inspect a release on Windows. Open the MSI database read-only and extract only
# the application version resource's host file. No installer action is invoked.
param(
    [Parameter(Mandatory)][string]$Msi,
    [Parameter(Mandatory)][ValidateSet('Player','Encoder','Importer','Exporter')][string]$Role,
    [string]$Portable
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

function Get-SignedPublisher([string]$Path) {
    $signature = Get-AuthenticodeSignature -LiteralPath $Path
    if ($signature.Status -ne 'Valid' -or $signature.SignatureType -ne 'Authenticode' -or
        !$signature.TimeStamperCertificate -or !$signature.SignerCertificate) {
        throw "Expected a valid, timestamped Authenticode signature on $Path"
    }
    $signature.SignerCertificate.Subject
}

function Read-MsiRow([string]$Query) {
    $view = $database.OpenView($Query)
    [void]$view.Execute()
    $row = $view.Fetch()
    if ($null -eq $row -or $null -ne $view.Fetch()) { throw "Expected one MSI row for $Query" }
    return ,$row
}

$Msi = (Get-Item -LiteralPath $Msi).FullName
$publisher = Get-SignedPublisher $Msi
$installer = New-Object -ComObject WindowsInstaller.Installer
$database = $installer.OpenDatabase($Msi, 0)
$main = if ($Role -in 'Importer','Exporter') { "${Role}AZ10.prm" } else { "AZ10 $Role.exe" }
$product = (Read-MsiRow 'SELECT `Value` FROM `Property` WHERE `Property`=''ProductName''').StringData(1)
$version = (Read-MsiRow 'SELECT `Value` FROM `Property` WHERE `Property`=''ProductVersion''').StringData(1)
$media = (Read-MsiRow 'SELECT `Cabinet` FROM `Media`').StringData(1)
if ($product -cne "Azimuth AZ10 $Role" -or $media -cne '#Az10Payload.cab') {
    throw "Unexpected MSI identity or cabinet for $Role"
}
$entry = Read-MsiRow ('SELECT `File_`, `Digest` FROM `Az10Inventory` WHERE `Name`=''{0}''' -f $main)
$id = $entry.StringData(1)
$digest = $entry.StringData(2)
if ($id -cnotmatch '\AF[a-f0-9]{28}\z' -or $digest -notmatch '\A[a-f0-9]{64}\z') {
    throw 'Invalid MSI executable inventory'
}
$file = Read-MsiRow ('SELECT `FileName`, `FileSize` FROM `File` WHERE `File`=''{0}''' -f $id)
if ($file.StringData(1).Split('|')[-1] -cne $main) { throw 'Unexpected MSI file name' }

$dir = [IO.Directory]::CreateTempSubdirectory('az10-version-')
$cab = Join-Path $dir.FullName 'payload.cab'
$member = Join-Path $dir.FullName $id
$exe = Join-Path $dir.FullName $main
try {
    $record = Read-MsiRow 'SELECT `Data` FROM `_Streams` WHERE `Name`=''Az10Payload.cab'''
    $left = $record.DataSize(1)
    if ($left -le 0 -or $left -gt 512MB) { throw 'Unexpected cabinet size' }
    $stream = [IO.File]::Open($cab, 'CreateNew', 'Write')
    try {
        while ($left -gt 0) {
            $count = [Math]::Min(1MB, $left)
            # The MSI Automation binary format returns one character per byte.
            $bytes = [Text.Encoding]::Latin1.GetBytes($record.ReadStream(1, $count, 1))
            if ($bytes.Length -ne $count) { throw 'Short read from MSI cabinet' }
            $stream.Write($bytes, 0, $count)
            $left -= $count
        }
    } finally { $stream.Dispose() }

    & "$env:SystemRoot\System32\expand.exe" $cab "-F:$id" $dir.FullName | Out-Null
    if ($LASTEXITCODE -ne 0 -or (Get-Item -LiteralPath $member).Length -ne $file.IntegerData(2) -or
        (Get-FileHash -LiteralPath $member -Algorithm SHA256).Hash -ne $digest) {
        throw 'MSI executable does not match its inventory'
    }
    [IO.File]::Move($member, $exe)
    if ((Get-SignedPublisher $exe) -cne $publisher) { throw 'Different MSI and application publishers' }

    # The fourth numeric version component is the update build. FileVersion
    # text can contain a preview label and the MSI File.Version field is empty.
    $v = [Diagnostics.FileVersionInfo]::GetVersionInfo($exe)
    $actual = "$($v.FileMajorPart).$($v.FileMinorPart).$($v.FileBuildPart)"
    if (!$v.FileVersion -or $actual -cne $version) { throw 'MSI and executable versions differ' }

    if ($Portable) {
        $archive = [IO.Compression.ZipFile]::OpenRead((Get-Item -LiteralPath $Portable).FullName)
        try {
            $found = @($archive.Entries | Where-Object { $_.Name -eq $main })
            if ($found.Count -ne 1 -or $found[0].FullName -cne "AZ10-$Role-$version-Windows-x64/$main" -or
                $found[0].Length -ne $file.IntegerData(2)) { throw 'Unexpected portable executable' }
            $stream = $found[0].Open()
            try {
                if ((Get-FileHash -InputStream $stream -Algorithm SHA256).Hash -ne $digest) {
                    throw 'Portable executable differs from the MSI'
                }
            } finally { $stream.Dispose() }
        } finally { $archive.Dispose() }
    }
} finally {
    foreach ($path in $cab, $member, $exe) { [IO.File]::Delete($path) }
    $dir.Delete()
}
[ordered]@{ version = $actual; build = $v.FilePrivatePart } | ConvertTo-Json -Compress
