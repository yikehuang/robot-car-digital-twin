function Resolve-SquarePausePort([string]$Port) {
    if ($Port) {
        if ($Port -notmatch '^COM[1-9]\d*$') { throw 'Enter a Windows COM port, for example COM5.' }
        if ($Port -notin [IO.Ports.SerialPort]::GetPortNames()) { throw "$Port is not connected." }
        return $Port
    }

    $ports = @(Get-PnpDevice -PresentOnly -Class Ports -ErrorAction SilentlyContinue |
        ForEach-Object {
            if ($_.FriendlyName -match '\bCH9102\b.*\((COM\d+)\)') {
                $Matches[1]
            }
        } | Sort-Object -Unique)
    if ($ports.Count -eq 1) { return $ports[0] }
    if ($ports.Count -gt 1) { throw 'Multiple USB serial ports found. Enter the robot COM port explicitly.' }
    throw 'Robot USB serial port not found. Connect a USB data cable or enter the COM port explicitly.'
}

function Open-SquarePauseSerial([string]$Port) {
    $serial = [IO.Ports.SerialPort]::new($Port, 115200)
    $serial.Encoding = [Text.UTF8Encoding]::new($false)
    $serial.NewLine = "`n"
    $serial.ReadTimeout = 250
    $serial.WriteTimeout = 1200
    try { $serial.Open() } catch { $serial.Dispose(); throw }
    return $serial
}

function Invoke-SquarePauseSerial($Serial, [string]$Command, [string]$Expected, [int]$TimeoutMs = 3500) {
    $Serial.DiscardInBuffer()
    $Serial.WriteLine($Command)
    $clock = [Diagnostics.Stopwatch]::StartNew()
    while ($clock.ElapsedMilliseconds -lt $TimeoutMs) {
        try { $line = $Serial.ReadLine().TrimEnd("`r") }
        catch [TimeoutException] { continue }
        if ($line -match $Expected) { return $line }
        if ($line -eq 'WIFI error=unknown_command') { throw 'This firmware needs an update. Run Flash-SquarePause first.' }
        if ($line -eq 'WIFI error=robot_must_be_stopped') { throw 'Stop the robot and check that its motor board is powered.' }
        if ($line -match '^(WIFI error=|CONTROL (invalid_key|storage_failed))') {
            throw 'The robot could not save these settings. Check the entries and try again.'
        }
    }
    throw 'The robot did not answer over USB. Check the COM port, battery and firmware.'
}

function Read-SquarePauseOptions($Serial) {
    $line = Invoke-SquarePauseSerial $Serial 'NET OPTIONS' '^WIFI_OPTIONS \{'
    return $line.Substring('WIFI_OPTIONS '.Length) | ConvertFrom-Json
}

function New-SquarePauseSecret([int]$Bytes) {
    $buffer = New-Object byte[] $Bytes
    $rng = [Security.Cryptography.RandomNumberGenerator]::Create()
    try { $rng.GetBytes($buffer) } finally { $rng.Dispose() }
    return [BitConverter]::ToString($buffer).Replace('-', '').ToLowerInvariant()
}
