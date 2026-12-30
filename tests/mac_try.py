"""Temporary: does Safari on the Mac test machine show any WebGL at all? No Arderica code here."""
import os, pathlib, subprocess, threading, time
t = threading.Timer(150, lambda: (print("late", flush=True), os._exit(0))); t.daemon = True; t.start()
p = pathlib.Path("plain.html").resolve()
p.write_text("""<!doctype html><title>plain</title><body style="margin:120px 40px;font:20px sans-serif">Green: 2D. Red: WebGL, WebGL2.<br><canvas width=200 height=200></canvas> <canvas width=200 height=200></canvas> <canvas width=200 height=200></canvas><p id=r></p>
<script>const[a,b,c]=document.querySelectorAll('canvas'),x=a.getContext('2d');x.fillStyle='#0a0';x.fillRect(0,0,200,200);const o=[];for(const[k,n]of[[b,'webgl'],[c,'webgl2']]){const g=k.getContext(n);if(!g){o.push(n+' none');continue}const f=()=>{g.clearColor(1,0,0,1);g.clear(g.COLOR_BUFFER_BIT);const q=new Uint8Array(4);g.readPixels(9,9,1,1,g.RGBA,g.UNSIGNED_BYTE,q);if(!f.n)o.push(n+' drew '+q),r.textContent=o.join(' | ');f.n=1;requestAnimationFrame(f)};requestAnimationFrame(f)}</script>""")
subprocess.run(["open", "-a", "Safari", str(p)])
for i in 1, 2: time.sleep(20); subprocess.run(["screencapture", "-x", f"window-try-safari{i}.png"])
subprocess.run(["sw_vers"]); os._exit(0)
