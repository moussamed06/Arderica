"""Opens a real Arderica window with a model, uses it, takes a picture and closes it. Windows and Mac: python tests/check_window.py"""
import base64, gzip, json, os, pathlib, subprocess, sys, tempfile, threading, time
from arderica import window
HERE = pathlib.Path(__file__).resolve().parent; seen = {}
def ask(w, js, want=lambda v: v, wait=60):
    end = time.time() + wait; v = None
    while time.time() < end:
        try: v = w.evaluate_js(js)
        except Exception as e: v = None; seen["last error"] = str(e)
        if want(v): return v
        time.sleep(.5)
    raise SystemExit(f"no answer to: {js} (last: {v!r})")
def picture():
    shot = str(pathlib.Path("window.png").resolve())
    if sys.platform == "darwin": subprocess.run(["screencapture", "-x", shot])
    else: subprocess.run(["powershell", "-NoProfile", "-Command", "Add-Type -A System.Windows.Forms,System.Drawing;$b=[Windows.Forms.SystemInformation]::VirtualScreen;$i=New-Object Drawing.Bitmap $b.Width,$b.Height;[Drawing.Graphics]::FromImage($i).CopyFromScreen($b.Location,[Drawing.Point]::Empty,$b.Size);$i.Save('" + shot + "')"])
def use(w):
    try:
        w.events.loaded.wait(60)
        time.sleep(8); picture(); seen["webgl2"] = ask(w, "String(!!document.createElement('canvas').getContext('webgl2'))")
        seen["page"] = w.evaluate_js("document.body.innerText.slice(0,160)")
        seen["model"] = ask(w, "viewer.s.M?viewer.s.M.name+', '+viewer.s.M.steps.length+' dates':''", wait=30)
        seen["python"] = ask(w, "(()=>{if(!window._r){window._r='';fetch('/api/run',{method:'POST',headers:{'X-Token':LOCAL.token},body:JSON.stringify({code:'print(6*7)'})}).then(r=>r.text()).then(t=>window._r='answered '+t)}return window._r})()", lambda v: v and "42" in v)
        seen["3D"] = json.loads(ask(w, (HERE / "gl_probe.js").read_text(encoding="utf-8")))
        pathlib.Path("window-3d.png").write_bytes(base64.b64decode(w.evaluate_js("window._png").split(",")[1]))
        seen["ok"] = seen["3D"]["colours"] > 50   # an empty 3D view has only its background and the text. GitHub's Macs draw 3D but Apple's web view does not show it there, so look at window-3d.png
    except BaseException as e: seen["error"] = repr(e)
    finally: w.destroy()
def late(): print('stopped after 4 minutes', seen, flush=True); os._exit(1)
t = threading.Timer(240, late); t.daemon = True; t.start()   # a box that waits for a person must not hold the test
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
    for f in (HERE.parent / "examples/spe1").glob("*.gz"): (pathlib.Path(d) / f.stem).write_bytes(gzip.decompress(f.read_bytes()))
    window.main([str(pathlib.Path(d) / "SPE1")], use)
print(seen); sys.exit(not seen.get("ok"))
