param(
    [string]$Port,
    [string]$ArduinoCli = $env:ARDUINO_CLI,
    [string]$ArduinoConfig = $env:ARDUINO_CLI_CONFIG,
    [switch]$BuildOnly
)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\SquarePause-Usb.ps1"
$repo = Split-Path $PSScriptRoot -Parent
$localConfig = Join-Path $repo 'robot-deploy.local.json'

try {
    if (-not $ArduinoCli) { $ArduinoCli = (Get-Command arduino-cli -ErrorAction SilentlyContinue).Source }
    if (-not $ArduinoCli) { throw 'Install Arduino CLI and add it to PATH, or supply -ArduinoCli.' }
    if (-not $ArduinoConfig) {
        $ideConfig = Join-Path $env:USERPROFILE '.arduinoIDE\arduino-cli.yaml'
        if (Test-Path -LiteralPath $ideConfig -PathType Leaf) { $ArduinoConfig = $ideConfig }
    }
    $cliOptions = @()
    if ($ArduinoConfig) { $cliOptions += @('--config-file', $ArduinoConfig) }

    if (-not $BuildOnly) {
        $Port = Resolve-SquarePausePort $Port
        Write-Host "Preparing Square Pause for $Port. Leave the robot idle with both wheels raised."
    }

    if (-not (Test-Path -LiteralPath $localConfig)) {
        $suffix = New-SquarePauseSecret 3
        $defaults = [ordered]@{
            hotspot_ssid = "UOB_Square_$suffix"
            hotspot_password = New-SquarePauseSecret 12
            hostname = "square-$suffix"
        }
        [IO.File]::WriteAllText($localConfig, ($defaults | ConvertTo-Json) + [Environment]::NewLine)
    }
    $config = Get-Content -LiteralPath $localConfig -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($config.hotspot_ssid -cnotmatch '^[A-Za-z0-9_-]{1,32}$' -or
        $config.hotspot_password -cnotmatch '^[A-Za-z0-9_-]{8,63}$' -or
        $config.hostname -cnotmatch '^[a-z0-9](?:[a-z0-9-]{0,30}[a-z0-9])?$') {
        throw 'Invalid hotspot settings in robot-deploy.local.json.'
    }

    $source = Join-Path $repo 'robot-programs\StampC3_SquarePause'
    $build = Join-Path $repo 'build\square-pause-flash'
    $sketch = Join-Path $build 'sketch\StampC3_SquarePause'
    $binary = Join-Path $build 'output'
    New-Item -ItemType Directory -Path $sketch, $binary -Force | Out-Null
    Get-ChildItem -LiteralPath $source -File | Where-Object Extension -in '.ino', '.cpp', '.h' |
        Copy-Item -Destination $sketch -Force
    $header = Join-Path $sketch 'RobotSharedConfig.h'
    $content = [IO.File]::ReadAllText($header)
    $settings = @{
        ROBOT_AP_SSID = $config.hotspot_ssid
        ROBOT_AP_PASSWORD = $config.hotspot_password
        ROBOT_MDNS_HOST = $config.hostname
    }
    foreach ($name in $settings.Keys) {
        $pattern = '(\b' + $name + '\[\]\s*=\s*)"[^"]*"'
        if ([regex]::Matches($content, $pattern).Count -ne 1) { throw "Missing firmware setting $name." }
        $content = $content -replace $pattern, ('$1"' + $settings[$name] + '"')
    }
    [IO.File]::WriteAllText($header, $content)

    $fqbn = 'm5stack:esp32:m5stack_stamp_c3:CDCOnBoot=default,FlashMode=dio,UploadSpeed=921600'
    & $ArduinoCli @cliOptions compile --fqbn $fqbn --output-dir $binary $sketch
    if ($LASTEXITCODE -ne 0) { throw 'Build failed. Check the Arduino CLI and installed M5Stack ESP32 board support.' }
    if ($BuildOnly) { Write-Host 'Build complete.'; exit 0 }

    if ($Port -ne (Resolve-SquarePausePort $Port)) { throw 'The selected USB port changed during the build.' }
    & $ArduinoCli @cliOptions upload --fqbn $fqbn --port $Port --input-dir $binary $sketch
    if ($LASTEXITCODE -ne 0) { throw "Upload failed on $Port. Close other serial tools and check the USB cable." }
    Write-Host "Upload complete on $Port. Open Set-SquarePause-WiFi to configure or check the running firmware."
} catch {
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}
