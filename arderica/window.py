"""Arderica in a window of its own, without a browser tab or a terminal.
Usage: arderica-window [CASE] [--tab]      CASE: path of a model, with or without .EGRID
       --tab: use a tab of the usual browser instead, until Ctrl+C
It shows the same page as `arderica`, from the same private address. Windows and Mac draw it with the web view that is
part of the system, through pywebview. Elsewhere, Chrome, Chromium, Edge or Brave opens it as a plain window."""
import argparse, os, pathlib, shutil, socket, subprocess, sys, threading, webbrowser
from http.server import ThreadingHTTPServer
from .app import State, files, handler
HERE = pathlib.Path(__file__).resolve().parent
def store(port):
    """Where the window keeps its settings, such as light or dark. One folder for each window that is open at the same time."""
    home = pathlib.Path.home(); d = pathlib.Path(os.environ.get("LOCALAPPDATA", home)) if sys.platform == "win32" else home / "Library/Application Support" if sys.platform == "darwin" else pathlib.Path(os.environ.get("XDG_DATA_HOME") or home / ".local/share")
    d = d / ("arderica" if sys.platform not in ("win32", "darwin") else "Arderica") / f"window-{port}"; d.mkdir(parents=True, exist_ok=True); return d
def free(port):
    with socket.socket() as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE if sys.platform == "win32" else socket.SO_REUSEADDR, 1)
        try: s.bind(("127.0.0.1", port)); return True
        except OSError: return False
def browser():
    """A browser that can show a page as a plain window, or None."""
    names = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "microsoft-edge-stable", "brave-browser", "msedge", "chrome"]
    more = [pathlib.Path(os.environ.get(v, "")) / p for v in ("ProgramFiles(x86)", "ProgramFiles") for p in ("Microsoft/Edge/Application/msedge.exe", "Google/Chrome/Application/chrome.exe")] if sys.platform == "win32" else []
    return next((p for p in map(shutil.which, names) if p), None) or next((str(p) for p in more if p.is_file()), None)
def plain(url, port):
    """Opens the page as a plain browser window, with its own profile, and waits until it is closed."""
    exe = browser()
    if not exe: raise RuntimeError("No Chrome, Chromium, Edge or Brave was found to draw the window. Start Arderica with: arderica")
    snap = pathlib.Path("/snap/bin/chromium").exists() and "chromium" in exe   # this one may not write to hidden folders
    where = pathlib.Path.home() / f"snap/chromium/common/arderica-{port}" if snap else store(port)
    subprocess.run([exe, f"--app={url}", f"--user-data-dir={where}", "--class=Arderica", "--no-first-run", "--no-default-browser-check", "--start-maximized"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def native(url, S, port, check=None):
    """Opens the page in the web view of the system and waits until it is closed. False if this computer has none."""
    try: import webview
    except ImportError: return False
    if sys.platform == "win32":
        import ctypes; ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("site.arderica")   # its own place in the taskbar
        from webview.platforms.winforms import is_chromium
        if not is_chromium: return False   # an old Windows without WebView2
    webview.settings["ALLOW_DOWNLOADS"] = True
    w = webview.create_window("Arderica", url, width=1280, height=800, min_size=(400, 480), maximized=True, text_select=True, zoomable=True)
    def closing(): w.confirm_close = S.flow["state"] == "running"
    w.events.closing += closing
    webview.start(check, w if check else None, private_mode=False, storage_path=str(store(port)), icon=str(HERE / "web" / ("arderica.ico" if sys.platform == "win32" else "arderica.png")), localization={"global.quitConfirmation": "A simulation is running. Closing Arderica stops it. Close anyway?"})
    return True
def tell(text):
    """Without a terminal, an error needs a message box."""
    if sys.platform == "win32": import ctypes; ctypes.windll.user32.MessageBoxW(None, text, "Arderica", 0x10)
    elif sys.platform == "darwin": subprocess.run(["osascript", "-e", "on run a", "-e", 'display alert "Arderica" message (item 1 of a)', "-e", "end run", text])
    elif shutil.which("notify-send"): subprocess.run(["notify-send", "Arderica", text])
    if sys.stderr: print(text, file=sys.stderr)
def main(argv=None, check=None):
    a = argparse.ArgumentParser(prog="arderica-window", description=__doc__.split("\n")[0]); a.add_argument("case", nargs="?"); a.add_argument("--tab", action="store_true"); a = a.parse_args(argv)
    socket.getfqdn = lambda name="": name   # the search for this computer's network name can take half a minute on a Mac
    if sys.platform == "win32":   # programs started from a window without a terminal must not open one
        class Quiet(subprocess.Popen):
            def __init__(self, *a, **k): k.setdefault("creationflags", subprocess.CREATE_NO_WINDOW); super().__init__(*a, **k)
        subprocess.Popen = Quiet
    S = State(); s = None
    try:
        if a.case: files(a.case); S.case = str(pathlib.Path(a.case).expanduser().resolve())
        port = next(p for p in range(8765, 8865) if free(p)); s = ThreadingHTTPServer(("127.0.0.1", port), handler(S, port)); s.daemon_threads = True
        threading.Thread(target=s.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{port}/?token={S.token}"
        if a.tab:
            print(f"Open this address: {url}\nKeep this terminal open while you use Arderica. Press Ctrl+C to stop.", flush=True); webbrowser.open(url); threading.Event().wait()
        elif not native(url, S, port, check): plain(url, port)
    except KeyboardInterrupt: pass
    except Exception as e: tell(str(e) or type(e).__name__); raise SystemExit(1)
    finally:
        if s: s.shutdown()
        S.stop()
        if S.proc and S.proc.poll() is None: S.proc.terminate()
        shutil.rmtree(S.data, ignore_errors=True)
if __name__ == "__main__": main()
