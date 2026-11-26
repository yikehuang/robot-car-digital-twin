param([string]$Port, [switch]$CheckUi)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\SquarePause-Usb.ps1"
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
[Windows.Forms.Application]::EnableVisualStyles()

$sketch = Join-Path (Split-Path $PSScriptRoot -Parent) 'robot-programs\DigitalTwin_SquarePause'
$keyFile = Join-Path $sketch 'robot-control.key'
$hostFile = Join-Path $sketch 'robot-host.txt'
$form = New-Object Windows.Forms.Form
$form.Text = 'Square Pause | Wi-Fi and control key'
$form.StartPosition = 'CenterScreen'
$form.ClientSize = [Drawing.Size]::new(540, 336)
$form.FormBorderStyle = 'FixedDialog'
$form.MaximizeBox = $false
$form.Font = [Drawing.Font]::new('Segoe UI', 10)

function Add-Control([string]$Type, [int]$X, [int]$Y, [int]$Width, [int]$Height, [string]$Caption = '') {
    $widget = New-Object "Windows.Forms.$Type"
    $widget.SetBounds($X, $Y, $Width, $Height)
    $widget.Text = $Caption
    $form.Controls.Add($widget)
    return $widget
}

$null = Add-Control Label 16 19 100 24 'USB port'
$portBox = Add-Control TextBox 122 16 100 26 $Port
$read = Add-Control Button 232 14 290 30 'Read saved settings from robot'
$null = Add-Control Label 16 60 100 24 'Save in'
$slot = Add-Control ComboBox 122 57 400 28
$slot.DropDownStyle = 'DropDownList'
$slot.Items.AddRange(@('Preferred network', 'Backup network'))
$slot.SelectedIndex = 0
$null = Add-Control Label 16 98 100 24 'Wi-Fi name'
$wifi = Add-Control ComboBox 122 95 271 28
$scan = Add-Control Button 403 93 119 30 'Find networks'
$null = Add-Control Label 16 136 100 24 'Password'
$password = Add-Control TextBox 122 133 400 26
$password.UseSystemPasswordChar = $true
$null = Add-Control Label 122 165 400 24 'Leave blank to use this robot''s saved password.'
$connect = Add-Control Button 16 201 187 33 'Connect to selected Wi-Fi'
$auto = Add-Control Button 213 201 138 33 'Automatic fallback'
$pair = Add-Control Button 361 201 161 33 'Pair control key'
$status = Add-Control Label 16 252 506 71 'Connect the stopped robot by USB. Leave the port blank for automatic detection.'

$inputs = @($read, $scan, $connect, $auto, $pair, $slot, $portBox, $wifi, $password)
$script:robotOptions = $null
$script:busy = $false
$form.Add_FormClosing({
    param($sender, $eventArgs)
    if ($script:busy) { $eventArgs.Cancel = $true }
})

function Show-SavedProfile {
    $wifi.Text = ''
    $password.Clear()
    if ($script:robotOptions) {
        $profile = $script:robotOptions.profiles[$slot.SelectedIndex]
        if ($profile.configured) { $wifi.Text = $profile.ssid }
    }
}

function Get-CurrentRobotOptions($Serial) {
    $script:robotOptions = Read-SquarePauseOptions $Serial
    $choice = 'Automatic fallback'
    if ($script:robotOptions.selected_profile -eq 0) { $choice = 'Preferred network only' }
    if ($script:robotOptions.selected_profile -eq 1) { $choice = 'Backup network only' }
    $options = $script:robotOptions
    $status.Text = if ($options.state -eq 'connected') {
        "$choice | Connected to $($options.connected_ssid). Robot IP: $($options.upstream_ip)"
    } else {
        "$choice | $($options.state). Robot hotspot IP: $($options.ap_ip)"
    }
    return $options
}

function Invoke-SetupAction([scriptblock]$Action) {
    $script:busy = $true
    foreach ($inputControl in $inputs) { $inputControl.Enabled = $false }
    $form.UseWaitCursor = $true
    try { & $Action } catch { $status.Text = $_.Exception.Message } finally {
        $form.UseWaitCursor = $false
        foreach ($inputControl in $inputs) { $inputControl.Enabled = $true }
        $script:busy = $false
    }
}

function Invoke-OnRobot([scriptblock]$Action) {
    $selectedPort = Resolve-SquarePausePort $portBox.Text.Trim()
    $serial = Open-SquarePauseSerial $selectedPort
    try { & $Action $serial } finally { $serial.Dispose() }
}

function Save-ConnectedAddress($Options) {
    $address = $null
    if ($Options.state -ne 'connected' -or
        ![Net.IPAddress]::TryParse($Options.upstream_ip, [ref]$address) -or
        $address.AddressFamily -ne [Net.Sockets.AddressFamily]::InterNetwork -or
        $address.Equals([Net.IPAddress]::Any)) { return $false }
    [IO.File]::WriteAllText($hostFile, $address.ToString())
    return $true
}

function Wait-ForWiFi($Serial) {
    $status.Text = 'Settings saved. Waiting for the robot to join Wi-Fi...'
    $status.Refresh()
    Start-Sleep -Milliseconds 1400
    $deadline = [DateTime]::UtcNow.AddSeconds(25)
    do {
        $options = Get-CurrentRobotOptions $Serial
        if (Save-ConnectedAddress $options) {
            $status.Text += ' Saved IP for the Digital Twin.'
            return
        }
        $status.Refresh()
        [Windows.Forms.Application]::DoEvents()
        Start-Sleep -Milliseconds 700
    } while ([DateTime]::UtcNow -lt $deadline)
    $status.Text = 'Settings saved. Wi-Fi did not connect within 25 seconds. Check the password and use a 2.4 GHz network.'
}

$slot.Add_SelectedIndexChanged({ Show-SavedProfile })
$read.Add_Click({
    Invoke-SetupAction {
        Invoke-OnRobot {
            param($serial)
            $options = Get-CurrentRobotOptions $serial
            if ($options.selected_profile -ge 0) { $slot.SelectedIndex = $options.selected_profile }
            Show-SavedProfile
            if (Save-ConnectedAddress $options) { $status.Text += ' Saved IP for the Digital Twin.' }
        }
    }
})
$scan.Add_Click({
    Invoke-SetupAction {
        $current = $wifi.Text
        $networks = @(& netsh.exe wlan show networks mode=ssid | ForEach-Object {
            if ($_ -match '^\s*SSID\s+\d+\s*:\s*(.+)$') { $Matches[1] }
        } | Sort-Object -Unique)
        $wifi.Items.Clear()
        foreach ($network in $networks) { [void]$wifi.Items.Add($network) }
        $wifi.Text = $current
        if ($networks.Count) {
            $status.Text = 'Choose a network seen by this PC, or type a name manually. The robot needs 2.4 GHz.'
        } else {
            $status.Text = 'Windows returned no network names. Type the Wi-Fi name manually.'
        }
    }
})
$connect.Add_Click({
    Invoke-SetupAction {
        $name = $wifi.Text
        $pass = $password.Text
        $id = $slot.SelectedIndex
        $encoding = [Text.Encoding]::UTF8
        if ($encoding.GetByteCount($name) -notin (1..32) -or $name -match '[\x00-\x1f\x7f]') {
            throw 'Enter a Wi-Fi name between 1 and 32 UTF-8 bytes, with no control characters.'
        }
        if ($pass -and ($encoding.GetByteCount($pass) -notin (8..63) -or $pass -match '[\x00-\x1f\x7f]')) {
            throw 'The Wi-Fi password must be 8 to 63 UTF-8 bytes, with no control characters.'
        }
        Invoke-OnRobot {
            param($serial)
            $options = Get-CurrentRobotOptions $serial
            $saved = $options.profiles[$id]
            if ($pass) {
                $command = "NET SET $id $name" + [char]9 + $pass
                $null = Invoke-SquarePauseSerial $serial $command "^WIFI saved profile=$id$"
                $password.Clear()
            } elseif (!$saved.configured -or $saved.ssid -cne $name) {
                throw 'Enter the password for this network, or select its existing saved slot.'
            }
            $null = Invoke-SquarePauseSerial $serial "NET USE $id" "^WIFI selected=$id$"
            Wait-ForWiFi $serial
        }
    }
})
$auto.Add_Click({
    Invoke-SetupAction {
        Invoke-OnRobot {
            param($serial)
            $options = Get-CurrentRobotOptions $serial
            if (!($options.profiles | Where-Object configured)) { throw 'Save a Wi-Fi network before enabling fallback.' }
            $null = Invoke-SquarePauseSerial $serial 'NET USE AUTO' '^WIFI selected=-1$'
            Wait-ForWiFi $serial
        }
    }
})
$pair.Add_Click({
    Invoke-SetupAction {
        Invoke-OnRobot {
            param($serial)
            $null = Get-CurrentRobotOptions $serial
            if (Test-Path -LiteralPath $keyFile -PathType Leaf) {
                $key = [IO.File]::ReadAllText($keyFile).Trim().ToLowerInvariant()
                if ($key -notmatch '^[a-f0-9]{32}$') { throw 'The local robot-control.key is invalid. Back it up before generating a fresh key.' }
            } else {
                $key = New-SquarePauseSecret 16
                [IO.File]::WriteAllText($keyFile, $key)
            }
            $null = Invoke-SquarePauseSerial $serial "NET CONTROLKEY $key" '^CONTROL key_saved_restart_required$'
            $status.Text = 'Key saved on this PC and the robot. Power-cycle the StampC3, then reopen the Digital Twin.'
        }
    }
})

if ($CheckUi) {
    if ($slot.Items.Count -ne 2 -or !$password.UseSystemPasswordChar) { throw 'Wi-Fi window validation failed.' }
    $form.Dispose()
    Write-Output 'Wi-Fi configuration window loaded successfully.'
    exit 0
}
[void]$form.ShowDialog()
$form.Dispose()
