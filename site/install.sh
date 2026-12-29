#!/bin/sh
# Installs or updates Arderica on a Mac or on Linux, for you only. No administrator rights, Python or Git needed.
#   curl -LsSf https://arderica.site/install.sh | sh
# It gets uv (https://docs.astral.sh/uv, a free installer for Python programs), then Arderica with its own Python,
# and, on Linux, the OPM Flow simulator. It puts an Arderica icon on the desktop (Mac) or in the list of apps (Linux).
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
  if [ "$(uname -sm)" != 'Linux x86_64' ]; then get "arderica @ $from"
  elif ! get "arderica[simulation] @ $from"; then
    echo 'The OPM Flow simulator could not be added. Installing Arderica without it.'
    get "arderica @ $from"
  fi
  "$uv" tool update-shell --quiet 2>/dev/null || true

  echo '3 of 3  Making the icon'
  mkdir -p "$keep"
  # The start file looks for a free port, so that Arderica can be open twice. It also skips the search
  # for this computer's network name, which can take half a minute on a Mac and is not needed.
  cat > "$keep/start.py" <<'START'
import socket, sys
from arderica.app import main
socket.getfqdn = lambda name="": name
def free(port):
    with socket.socket() as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try: s.bind(("127.0.0.1", port)); return True
        except OSError: return False
port = next(p for p in range(8765, 8865) if free(p))
print("Arderica opens in your browser. Keep this window open while you use it. Press Ctrl+C to stop Arderica.", flush=True)
sys.argv = ["arderica", "--port", str(port), *sys.argv[1:]]; main()
START
  printf '#!/bin/sh\nexec "%s/arderica/bin/python" "%s/start.py" "$@"\n' "$("$uv" tool dir)" "$keep" > "$keep/start"
  chmod +x "$keep/start"
  if [ "$(uname)" = Darwin ]; then
    [ ! -d "$HOME/Desktop" ] || { cp "$keep/start" "$HOME/Desktop/Arderica.command" && chmod +x "$HOME/Desktop/Arderica.command"; } || echo 'No icon could be made. Start it with: arderica'
    where='the Arderica icon on your desktop'
  else
    apps="${XDG_DATA_HOME:-$HOME/.local/share}/applications"; mkdir -p "$apps"
    curl -LsSf https://arderica.site/app-icon-180.png -o "$keep/icon.png" || true
    printf '[Desktop Entry]\nType=Application\nName=Arderica\nComment=Reservoir models in 3D\nExec="%s"\nIcon=%s\nTerminal=true\nCategories=Science;\n' "$keep/start" "$keep/icon.png" > "$apps/arderica.desktop"
    where='Arderica in your list of apps'
  fi
  printf '\nDone. Next time, use %s. To update, paste the same line again.\n' "$where"
  [ -n "${ARDERICA_NO_START:-}" ] || exec "$keep/start"
}
main
