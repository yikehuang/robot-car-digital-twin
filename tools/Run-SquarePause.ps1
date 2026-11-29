param([string]$ProcessingHome, [string]$RobotHost, [string]$KeyFile, [switch]$Demo, [switch]$StraightCalibration, [switch]$LeftTurnCalibration, [switch]$RightTurnCalibration, [ValidateSet('82.7','83','83.6','84.5')][string]$TrackWidthMm)
$ErrorActionPreference = 'Stop'
if (([int]$StraightCalibration.IsPresent + [int]$LeftTurnCalibration.IsPresent + [int]$RightTurnCalibration.IsPresent) -gt 1) { throw 'Select one calibration mode.' }
. (Join-Path $PSScriptRoot 'Processing-Paths.ps1')
$repo = Split-Path $PSScriptRoot -Parent
$processing = Resolve-Processing $ProcessingHome
$source = Join-Path $repo 'robot-programs\DigitalTwin_SquarePause'
$build = Join-Path $repo 'build\square-pause'
$classes = Join-Path $build 'classes'
$javaSource = Join-Path $build 'source\DigitalTwin_SquarePause.java'
$classFile = Join-Path $classes 'DigitalTwin_SquarePause.class'
New-Item -ItemType Directory -Path $classes -Force | Out-Null
$cp = Processing-ClassPath $processing $classes
$latestSketch = Get-ChildItem -LiteralPath $source -Filter '*.pde' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
if (!(Test-Path -LiteralPath $classFile) -or $latestSketch.LastWriteTime -gt (Get-Item -LiteralPath $classFile).LastWriteTime) {
    $buildStarted = Get-Date
    $preprocessorOutput = & (Join-Path $processing.Bin 'java.exe') -cp $cp processing.mode.java.Commander "--sketch=$source" "--output=$build" --force --build 2>&1
    # Some installations generate the Java source before reporting net.jar missing.
    if (!(Test-Path -LiteralPath $javaSource) -or (Get-Item -LiteralPath $javaSource).LastWriteTime -lt $buildStarted.AddSeconds(-2)) {
        $preprocessorOutput | Out-Host
        throw 'Processing did not generate the Square Pause source.'
    }
    New-Item -ItemType Directory -Path $classes -Force | Out-Null
    & (Join-Path $processing.Bin 'javac.exe') -encoding UTF-8 -cp $cp -d $classes $javaSource
    if ($LASTEXITCODE -ne 0) { throw 'Square Pause desktop compilation failed.' }
}
if ($RobotHost -and $RobotHost -notmatch '^[A-Za-z0-9.-]{1,253}$') { throw 'Use a robot IP address or hostname.' }
$appOptions = @('-Dsquare.demo=' + $Demo.IsPresent.ToString().ToLowerInvariant())
if ($StraightCalibration) { $appOptions += '-Dsquare.straightCalibration=true' }
if (!$TrackWidthMm) { $TrackWidthMm = if ($LeftTurnCalibration) { '83.6' } else { '83' } }
if ($LeftTurnCalibration) { $appOptions += @('-Dsquare.leftTurnCalibration=true', "-Dsquare.calibrationTrackMm=$TrackWidthMm") }
if ($RightTurnCalibration) { $appOptions += @('-Dsquare.rightTurnCalibration=true', "-Dsquare.calibrationTrackMm=$TrackWidthMm") }
if ($RobotHost) { $appOptions += '-Dsquare.pause.host=' + $RobotHost }
if ($KeyFile) {
    $resolvedKey = (Resolve-Path -LiteralPath $KeyFile).Path
    $appOptions += '"-Dsquare.pause.keyFile=' + $resolvedKey + '"'
}
$logDir = Join-Path $repo 'run-logs'
New-Item -ItemType Directory -Path $logDir -Force | Out-Null
$logBase = Join-Path $logDir ('square-pause-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
$appOptions += @('-cp', ('"'+$cp+'"'), 'processing.core.PApplet', ('"--sketch-path='+$source+'"'), 'DigitalTwin_SquarePause')
$app = Start-Process -FilePath (Join-Path $processing.Bin 'javaw.exe') -ArgumentList $appOptions `
    -WorkingDirectory $source -WindowStyle Normal -RedirectStandardOutput ($logBase+'.out.log') `
    -RedirectStandardError ($logBase+'.err.log') -PassThru
Write-Output "Square Pause PID $($app.Id)"
