"""Temporary: does Safari on the Mac test machine show any WebGL at all? No Arderica code here."""
import os, pathlib, subprocess, threading, time
t = threading.Timer(150, lambda: (print("late", flush=True), os._exit(0))); t.daemon = True; t.start()
p = pathlib.Path("plain.html").resolve()
p.write_text("""<!doctype html><title>plain</title><body style="margin:120px 40px;font:20px sans-serif">Green: 2D. Red: WebGL, WebGL2.<br><canvas width=200 height=200></canvas> <canvas width=200 height=200></canvas> <canvas width=200 height=200></canvas><p id=r></p>
<script>const[a,b,c]=document.querySelectorAll('canvas'),x=a.getContext('2d');x.fillStyle='#0a0';x.fillRect(0,0,200,200);const o=[];for(const[k,n]of[[b,'webgl'],[c,'webgl2']]){const g=k.getContext(n);if(!g){o.push(n+' none');continue}const f=()=>{g.clearColor(1,0,0,1);g.clear(g.COLOR_BUFFER_BIT);const q=new Uint8Array(4);g.readPixels(9,9,1,1,g.RGBA,g.UNSIGNED_BYTE,q);if(!f.n)o.push(n+' drew '+q),r.textContent=o.join(' | ');f.n=1;requestAnimationFrame(f)};requestAnimationFrame(f)}</script>""")
import http.server, functools, sys
H = type("H", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None})
threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", 8899), functools.partial(H, directory=str(p.parent))).serve_forever, daemon=True).start()
url = "http://127.0.0.1:8899/plain.html"; shot = lambda n: subprocess.run(["screencapture", "-x", f"window-try-{n}.png"], timeout=20)
BARE = """
import AppKit, WebKit, Foundation, sys
a = AppKit.NSApplication.sharedApplication(); a.setActivationPolicy_(0); r = Foundation.NSMakeRect(0, 0, 900, 600)
w = AppKit.NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(r, 15, 2, False); v = WebKit.WKWebView.alloc().initWithFrame_(r); w.setContentView_(v)
v.loadRequest_(Foundation.NSURLRequest.requestWithURL_(Foundation.NSURL.URLWithString_(sys.argv[1]))); w.makeKeyAndOrderFront_(None); a.activateIgnoringOtherApps_(True); a.run()
"""
for name, cmd in {"bare": [sys.executable, "-c", BARE, url], "chrome": ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--no-first-run", "--no-default-browser-check", "--user-data-dir=/tmp/chrome-try", "--use-mock-keychain", url], "safari": ["open", "-a", "Safari", url]}.items():
    try: q = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(18); shot(name); q.kill()
    except Exception as e: print("error", name, repr(e), flush=True)
os._exit(0)
