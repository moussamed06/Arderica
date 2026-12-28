/* The short demo on the first page: six buttons that work the controls of the real app in the frame. */
const $ = i => document.getElementById(i), wait = ms => new Promise(r => setTimeout(r, ms))
const stage = $('stage'), tell = $('say'), steps = [...document.querySelectorAll('#tour button')]
let app, doc, now = 0
const set = (id, v, kind = 'change') => { const e = doc.getElementById(id); if (e.type === 'checkbox') e.checked = v; else e.value = v; e.dispatchEvent(new app.Event(kind)) }
const click = q => doc.querySelector(q).click(), pressed = t => doc.querySelector(`[data-t=${t}]`).getAttribute('aria-pressed') === 'true'
function clean() {
  if (doc.getElementById('play').textContent === 'Pause') click('#play')
  for (const t of ['tools', 'code']) if (pressed(t)) click(`[data-t=${t}]`)
  set('prop', 'SOIL'); click('#reset'); set('who', ''); set('step', doc.getElementById('step').max, 'input')
}
const STEPS = [
  ['This is Norne, a real oil field off Norway. Yellow cells hold the most oil. Drag to turn it, scroll or pinch to zoom.', () => {}],
  ['Nine years in a few seconds. Injected water pushes the oil out, and the yellow shrinks.', () => { set('step', 0, 'input'); click('#play') }],
  ['Now only the cells that are still more than half full of oil. This is where an engineer would look next.', () => { set('fon', true); set('flo', 0.5); set('fhi', 1) }],
  ['Well B-2H. The curve shows its simulated oil rate beside the recorded one. Click any other well in the model to see its curve.', () => set('who', [...doc.getElementById('who').options].find(o => /B-2H/.test(o.textContent)).value)],
  ['How much oil is left, region by region? The first calculation loads Python into your browser. That can take half a minute; the next ones are quick.', async () => { click('[data-t=tools]'); set('tool', 'in_place'); await wait(100); doc.getElementById('form').requestSubmit() }],
  ['Four lines of Python colour the field by the oil that can still move. Change 0.2 to 0.3 and press “Run code”.', async () => { click('[data-t=code]'); const e = doc.getElementById('ex'); e.selectedIndex = 1; e.dispatchEvent(new app.Event('change')); await wait(100); click('#go') }],
]
async function go(i) {
  const me = ++now; steps.forEach((b, k) => k === i ? b.setAttribute('aria-current', 'step') : b.removeAttribute('aria-current')); tell.textContent = STEPS[i][0]
  clean(); await wait(150); if (me === now) await STEPS[i][1]()
}
async function begin() {
  const f = document.createElement('iframe'); f.title = 'Arderica with the Norne field'; f.src = 'demo/?example=norne'; f.allow = 'fullscreen'; stage.replaceChildren(f); tell.textContent = 'Getting the Norne field…'; f.focus()
  for (;;) {
    await wait(250); app = f.contentWindow; doc = f.contentDocument
    if (app?.viewer?.s?.M && !doc.getElementById('time').hidden) break
    const bad = doc?.getElementById('err'); if (bad && !bad.hidden) { tell.textContent = bad.textContent; return }
  }
  steps.forEach((b, i) => { b.disabled = false; b.onclick = () => go(i) }); await wait(300); go(0)
}
$('begin').onclick = begin
if (location.hash === '#start') begin()
