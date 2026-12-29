#!/bin/sh
# Installs or updates Arderica on a Mac or on Linux, for you only. No administrator rights, Python or Git needed.
#   curl -LsSf https://arderica.site/install.sh | sh
# It gets uv (https://docs.astral.sh/uv, a free installer for Python programs), then Arderica with its own Python,
# and, on Linux, the OPM Flow simulator. It puts an Arderica icon on the desktop (Mac) or in the list of apps (Linux).
# Arderica then opens in a window of its own.
# Remove it again:  uv tool uninstall arderica   and delete the icon.
set -eu
main() {
  from="${ARDERICA_FROM:-https://github.com/moussamed06/Arderica/archive/refs/heads/main.zip}"
  bin="$HOME/.local/bin"; keep="$HOME/.local/share/arderica"; export UV_TOOL_BIN_DIR="$bin"
  printf '\nInstalling Arderica. This takes a minute or two.\n'
  uv=$(command -v uv || true); [ -n "$uv" ] || { [ -x "$bin/uv" ] && uv="$bin/uv"; } || true
  if [ -z "$uv" ]; then
    echo '1 of 3  Getting uv, which installs Python programs'
    curl -LsSf https://astral.sh/uv/install.sh | UV_INSTALL_DIR="$bin" sh
    uv="$bin/uv"; [ -x "$uv" ] || { echo 'uv could not be installed. Check the internet connection.' >&2; exit 1; }
  fi
  echo '2 of 3  Getting Arderica and its own Python'
  get() { "$uv" tool install --force --python 3.12 --refresh-package arderica --reinstall-package arderica "$1"; }
  # OPM Flow has ready-made files only for Linux on Intel and AMD processors.
  if [ "$(uname -sm)" != 'Linux x86_64' ]; then get "arderica[window] @ $from"
  elif ! get "arderica[simulation] @ $from"; then
    echo 'The OPM Flow simulator could not be added. Installing Arderica without it.'
    get "arderica @ $from"
  fi
  "$uv" tool update-shell --quiet 2>/dev/null || true

  echo '3 of 3  Making the icon'
  mkdir -p "$keep"
  tool="$("$uv" tool dir)/arderica/bin"; web=$("$tool/python" -c 'import arderica, os; print(os.path.join(os.path.dirname(arderica.__file__), "web"))')
  rm -f "$keep/start.py"; printf '#!/bin/sh\nexec "%s/arderica-window" "$@"\n' "$tool" > "$keep/start"; chmod +x "$keep/start"
  if [ "$(uname)" = Darwin ]; then
    app="$HOME/Applications/Arderica.app"; mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
    sips -s format icns "$web/arderica.png" --out "$app/Contents/Resources/arderica.icns" >/dev/null || true
    cp "$keep/start" "$app/Contents/MacOS/Arderica"
    cat > "$app/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<plist version="1.0"><dict>
<key>CFBundleName</key><string>Arderica</string>
<key>CFBundleIdentifier</key><string>site.arderica</string>
<key>CFBundleExecutable</key><string>Arderica</string>
<key>CFBundleIconFile</key><string>arderica</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>NSHighResolutionCapable</key><true/>
</dict></plist>
PLIST
    touch "$app"
    # An earlier version put a file on the desktop that opened a terminal and a browser tab.
    if [ -d "$HOME/Desktop" ]; then rm -f "$HOME/Desktop/Arderica.command"; [ -e "$HOME/Desktop/Arderica" ] || ln -s "$app" "$HOME/Desktop/Arderica" || true; fi
    where='the Arderica icon on your desktop or in the Applications folder of your home folder'
  else
    apps="${XDG_DATA_HOME:-$HOME/.local/share}/applications"; mkdir -p "$apps"; cp "$web/arderica.png" "$keep/icon.png"; tab=''; term=false
    if ! "$tool/python" -c 'import sys; from arderica.window import browser; sys.exit(not browser())'; then
      tab=' --tab'; term=true; echo 'Arderica opens in a browser tab. For a window of its own, install Chrome or Chromium and paste the line again.'
    fi
    printf '[Desktop Entry]\nType=Application\nName=Arderica\nComment=Reservoir models in 3D\nExec="%s"%s\nIcon=%s\nTerminal=%s\nCategories=Science;\nStartupWMClass=Arderica\n' "$keep/start" "$tab" "$keep/icon.png" "$term" > "$apps/arderica.desktop"
    where='Arderica in your list of apps'
  fi
  printf '\nDone. Next time, use %s. To update, paste the same line again.\n' "$where"
  [ -z "${ARDERICA_NO_START:-}" ] || return 0
  if [ "$(uname)" = Darwin ]; then open -n "$app"
  elif [ -n "$tab" ]; then exec "$keep/start" --tab
  else nohup "$keep/start" >/dev/null 2>&1 & fi
}
main
