/* The scroll story on the first page: the real app in a frame, moved by the scroll position.
   Phones, data saving, reduced motion and browsers without WebGL 2 keep the still pictures that stand in the page. */
const mix = (a, b, t) => a + (b - a) * t, clamp = t => Math.min(1, Math.max(0, t)), ease = t => t * t * (3 - 2 * t)
const CSS = 'header,aside,#panel,#time,#msg,.grip,.cams,#errbox,#hid,#info button,#info select,#info table{display:none!important}body{display:flex!important;flex-direction:column;padding:0!important}main{flex:1;min-height:0}#info{display:block!important;border:0;max-height:none;overflow:hidden;background:var(--sky);padding:0 28px 20px;height:auto}#info[hidden]{display:none!important}'
export const dress = doc => { const s = doc.createElement('style'); s.textContent = CSS; doc.head.append(s); doc.documentElement.inert = true }
let last = {}
export const reset = () => { last = {} }
/* Puts the app in the state of one moment. p runs from 0 to 4: the step, and how far through it. */
export function pose(app, p) {
  const v = app.viewer, { st, cam, M } = v.s, doc = app.document, say = (id, kind) => doc.getElementById(id).dispatchEvent(new app.Event(kind))
  const [turn, cut, time, read] = [0, 1, 2, 3].map(i => ease(clamp((p - i - .15) / .7)))
  if (!last.home) last = { home: { ...cam }, at: 0 }
  Object.assign(cam, { k: '', yaw: mix(-.1, .55, turn) + mix(0, .12, time), pitch: mix(mix(.5, .7, turn), .85, cut), dist: last.home.dist * 1.06, x: last.home.x, y: last.home.y, z: last.home.z })
  v.draw()
  const now = performance.now(); if (now - last.at < 80) return false   // the app needs a moment to change cells or date
  const j = Math.round(mix(1, 8, cut)), s = Math.round(mix(0, M.steps.length - 1, time)), who = read > .02 ? '*' : ''
  if (j !== last.j) { st.box[4] = j; last.j = j; last.at = now; const e = doc.getElementById('b4'); e.value = j; say('b4', 'change') }
  else if (s !== last.s) { last.s = s; last.at = now; doc.getElementById('step').value = s; say('step', 'input') }
  else if (who !== last.who) { last.who = who; last.at = now; doc.getElementById('who').value = who; say('who', 'change') }
  else return true
  return false
}
const box = document.getElementById('story')
if (box) {
  const stage = box.querySelector('.view'), steps = [...box.querySelectorAll('.step')], figs = steps.map(s => s.querySelector('figure'))
  const wide = matchMedia('(min-width:901px) and (min-height:560px)'), calm = matchMedia('(prefers-reduced-motion:reduce)')
  const can = !navigator.connection?.saveData && !!document.createElement('canvas').getContext('webgl2')
  let on = false, frame, app, near = false, queued = false
  const where = () => { const h = innerHeight; let p = 0; steps.forEach((s, i) => { const r = s.getBoundingClientRect(); if (r.top < h / 2) p = i + clamp((h / 2 - r.top) / r.height) }); return p }
  const move = () => {
    queued = false; if (!on) return
    const p = where(), i = Math.min(3, Math.floor(p)); figs.forEach((f, k) => f.classList.toggle('on', k === i))
    if (app && near && !pose(app, p)) ask()
  }
  const ask = () => { if (!queued) { queued = true; requestAnimationFrame(move) } }
  async function load() {
    frame = document.createElement('iframe'); frame.src = 'demo/?example=norne'; frame.tabIndex = -1; frame.setAttribute('aria-hidden', 'true'); const f = frame; stage.append(f)
    for (let n = 0; n < 240; n++) {
      await new Promise(r => setTimeout(r, 250)); if (!f.isConnected) return
      const w = f.contentWindow, d = f.contentDocument
      if (w?.viewer?.s?.M && !d.getElementById('time').hidden) { await new Promise(r => setTimeout(r, 300)); if (!f.isConnected) return; reset(); dress(d); await new Promise(r => setTimeout(r, 200)); w.document.querySelector('[data-c="3d"]').click(); app = w; ask(); setTimeout(() => f.classList.add('on'), 700); return }
      if (d?.getElementById('err') && !d.getElementById('err').hidden) break
    }
    f.remove(); frame = null   // the still pictures stay
  }
  const layout = () => {
    const want = can && wide.matches && !calm.matches; if (want === on) return
    on = want; box.classList.toggle('live', on)
    if (on) stage.append(...figs); else { figs.forEach((f, i) => steps[i].append(f)); frame?.remove(); frame = app = null }
    if (on && near) load(); ask()
  }
  layout(); wide.addEventListener('change', layout); calm.addEventListener('change', layout); addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask)
  new IntersectionObserver(([e]) => { near = e.isIntersecting; if (near && on && !frame) load(); ask() }, { rootMargin: '600px 0px' }).observe(box)
}
