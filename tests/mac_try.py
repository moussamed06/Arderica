"""Temporary: finds out why the 3D view is drawn but not shown on the Mac test machine."""
import gzip, os, pathlib, subprocess, sys, tempfile, threading, time
from arderica import window
HERE = pathlib.Path(__file__).resolve().parent
t = threading.Timer(300, lambda: (print("late", flush=True), os._exit(0))); t.daemon = True; t.start()
shot = lambda n: subprocess.run(["screencapture", "-x", f"window-try-{n}.png"])
BOXES = """(()=>{const mk=(i,name,o,loop,gl2)=>{const c=document.createElement('canvas');c.width=c.height=90;c.style.cssText=`position:fixed;z-index:99999;top:420px;left:${290+i*100}px;width:90px;height:90px;outline:2px solid #000`;document.body.append(c);
if(!o){const x=c.getContext('2d');x.fillStyle='#0a0';x.fillRect(0,0,90,90);return}const g=c.getContext(gl2?'webgl2':'webgl',o);const f=n=>{g.clearColor(1,loop?(n%1000)/1000:0,0,1);g.clear(g.COLOR_BUFFER_BIT);if(loop)requestAnimationFrame(f)};requestAnimationFrame(f)};
mk(0,'2d');mk(1,'gl2 aa',{antialias:true},0,1);mk(2,'gl2 no aa',{antialias:false},0,1);mk(3,'gl2 loop',{antialias:true},1,1);mk(4,'gl2 keep',{preserveDrawingBuffer:true},0,1);mk(5,'gl1',{},0,0);mk(6,'gl2 opaque',{alpha:false},0,1);return document.visibilityState+' '+devicePixelRatio})()"""
def use(w):
    try:
        w.events.loaded.wait(60); time.sleep(8); print("state", w.evaluate_js(BOXES)); time.sleep(2); shot("a-boxes")
        w.evaluate_js("[...document.querySelectorAll('button')].find(b=>b.textContent.trim()=='Top').click()"); time.sleep(2); shot("b-top")
        w.resize(900, 600); time.sleep(3); shot("c-resized")
    except BaseException as e: print("error", repr(e))
    finally: w.destroy()
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
    for f in (HERE.parent / "examples/spe1").glob("*.gz"): (pathlib.Path(d) / f.stem).write_bytes(gzip.decompress(f.read_bytes()))
    page = str(pathlib.Path("spe1.html").resolve()); subprocess.run([str(pathlib.Path.home() / ".local/bin/arderica-page"), page, str(pathlib.Path(d) / "SPE1")])
    window.main([str(pathlib.Path(d) / "SPE1")], use)
subprocess.run(["open", "-a", "Safari", page]); time.sleep(15); shot("d-safari"); subprocess.run(["pkill", "-x", "Safari"])
subprocess.run(["open", "-na", "Google Chrome", "--args", "--no-first-run", "--no-default-browser-check", page]); time.sleep(15); shot("e-chrome")
subprocess.run(["sw_vers"]); os._exit(0)
