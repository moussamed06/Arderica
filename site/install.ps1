# Installs or updates Arderica on Windows, for you only. No administrator rights, Python or Git needed.
#   irm https://arderica.site/install.ps1 | iex
# It gets uv (https://docs.astral.sh/uv, a free installer for Python programs), then Arderica with its own Python,
# and puts an Arderica icon on the desktop and in the Start menu. Arderica then opens in a window of its own.
# Remove it again:  uv tool uninstall arderica   and delete the icons.
& {
  $ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
  [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
  $from = if ($env:ARDERICA_FROM) { $env:ARDERICA_FROM } else { 'https://github.com/moussamed06/Arderica/archive/refs/heads/main.zip' }
  $bin = "$env:USERPROFILE\.local\bin"; $home2 = "$env:LOCALAPPDATA\Arderica"; $env:UV_TOOL_BIN_DIR = $bin

  Write-Host "`nInstalling Arderica. This takes a minute or two." -ForegroundColor Cyan
  $uv = (Get-Command uv -ErrorAction SilentlyContinue).Source
  if (-not $uv -and (Test-Path "$bin\uv.exe")) { $uv = "$bin\uv.exe" }
  if (-not $uv) {
    Write-Host '1 of 3  Getting uv, which installs Python programs'
    $env:UV_INSTALL_DIR = $bin
    powershell -NoProfile -ExecutionPolicy Bypass -Command 'irm https://astral.sh/uv/install.ps1 | iex'
    $uv = "$bin\uv.exe"
    if (-not (Test-Path $uv)) { throw 'uv could not be installed. Check the internet connection. Some company computers block it: use https://arderica.site/demo/ instead.' }
  }
  Write-Host '2 of 3  Getting Arderica and its own Python'
  & $uv tool install --force --python 3.12 --refresh-package arderica --reinstall-package arderica "arderica[window] @ $from"
  if ($LASTEXITCODE -ne 0) { throw 'Arderica could not be installed. If it is open now, close its window and paste the line again.' }
  & $uv tool update-shell --quiet

  Write-Host '3 of 3  Making the icons'
  New-Item -ItemType Directory -Force $home2 | Out-Null
  $app = "$bin\arderica-window.exe"
  $py = "$(& $uv tool dir)\arderica\Scripts\python.exe"
  Copy-Item (& $py -c "import arderica, os; print(os.path.join(os.path.dirname(arderica.__file__), 'web', 'arderica.ico'))") "$home2\arderica.ico"
  # An earlier version started through this file, which opened a black window and a browser tab.
  Remove-Item "$home2\Arderica.cmd" -ErrorAction SilentlyContinue
  $shell = New-Object -ComObject WScript.Shell
  foreach ($place in 'Desktop', 'Programs') {
    $s = $shell.CreateShortcut((Join-Path ([Environment]::GetFolderPath($place)) 'Arderica.lnk'))
    $s.TargetPath = $app; $s.WorkingDirectory = $env:USERPROFILE; $s.Description = 'Reservoir models in 3D'
    $s.IconLocation = "$home2\arderica.ico"
    $s.Save()
  }
  Write-Host "`nDone. Next time, use the Arderica icon on your desktop. To update, paste the same line again." -ForegroundColor Green
  if (-not $env:ARDERICA_NO_START) { Start-Process $app }
}
