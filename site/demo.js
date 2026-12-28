/* The short demo on the first page: six steps that work the controls of the real app in the frame.
   On a phone it fills the screen, with the step's text and Back / Next above the app. */
const $ = i => document.getElementById(i), wait = ms => new Promise(r => setTimeout(r, ms))
const box = $('demo'), stage = $('stage'), tell = $('say'), steps = [...document.querySelectorAll('#tour button')], poster = [...stage.childNodes], hello = tell.textContent
const phone = matchMedia('(max-width:700px)')
let app, doc, now = 0, at = 0, ready = false
const set = (id, v, kind = 'change') => { const e = doc.getElementById(id); if (e.type === 'checkbox') e.checked = v; else e.value = v; e.dispatchEvent(new app.Event(kind)) }
const click = q => doc.querySelector(q).click(), pressed = t => doc.querySelector(`[data-t=${t}]`).getAttribute('aria-pressed') === 'true'
function clean() {
  if (doc.getElementById('play').textContent === 'Pause') click('#play')
  for (const t of ['tools', 'code']) if (pressed(t)) click(`[data-t=${t}]`)
  set('prop', 'SOIL'); click('#reset'); set('who', ''); set('step', doc.getElementById('step').max, 'input')
}
const STEPS = [   // text, what to do, and another text where the phone shows one thing at a time
  ['This is Norne, a real oil field off Norway. Yellow cells hold the most oil. Drag to turn it, pinch or scroll to zoom.', () => {}],
  ['Nine years in a few seconds. Injected water pushes the oil out, and the yellow shrinks.', () => { set('step', 0, 'input'); click('#play') }],
  ['Only the cells still more than half full of oil. This is where an engineer would look next.', () => { set('fon', true); set('flo', 0.5); set('fhi', 1) }],
  ['Well B-2H: its simulated oil rate beside the recorded one. Press any other well to see its curve.', () => set('who', [...doc.getElementById('who').options].find(o => /B-2H/.test(o.textContent)).value), 'Well B-2H: its simulated oil rate beside the recorded one. Close the curve, then press any other well in the model.'],
  ['How much oil is left in each region? The first calculation loads Python, which can take half a minute.', async () => { click('[data-t=tools]'); set('tool', 'in_place'); await wait(100); doc.getElementById('form').requestSubmit() }],
  ['Four lines of Python show the oil that can still move. Change 0.2 to 0.3 and press “Run code”.', async () => { click('[data-t=code]'); const e = doc.getElementById('ex'); e.selectedIndex = 1; e.dispatchEvent(new app.Event('change')); await wait(100); click('#go') }, 'Four lines of Python coloured the model by the oil that can still move. Press “Python” at the bottom to see it.'],
]
async function go(i) {
  const me = ++now; at = i; steps.forEach((b, k) => k === i ? b.setAttribute('aria-current', 'step') : b.removeAttribute('aria-current')); tell.textContent = box.classList.contains('full') && STEPS[i][2] || STEPS[i][0]
  $('count').textContent = `${i + 1} of ${STEPS.length}`; $('back').disabled = i === 0; $('next').disabled = false; $('next').textContent = i === STEPS.length - 1 ? 'Finish' : 'Next'
  clean(); await wait(150); if (me === now) await STEPS[i][1]()
}
function end() {
  now++; ready = false; box.classList.remove('full'); document.documentElement.classList.remove('still'); $('walk').hidden = true
  steps.forEach(b => { b.disabled = true; b.removeAttribute('aria-current') }); stage.replaceChildren(...poster); tell.textContent = hello; $('begin').focus({ preventScroll: true })
}
async function begin() {
  if (phone.matches) { box.classList.add('full'); document.documentElement.classList.add('still'); $('walk').hidden = false; $('count').textContent = ''; $('back').disabled = $('next').disabled = true; $('next').textContent = 'Next'; history.pushState({ demo: 1 }, '') }
  const f = document.createElement('iframe'); f.title = 'Arderica with the Norne field'; f.src = 'demo/?example=norne'; stage.replaceChildren(f); tell.textContent = 'Getting the Norne field, about 5 MB…'; f.focus()
  for (;;) {
    await wait(250); if (!f.isConnected) return
    app = f.contentWindow; doc = f.contentDocument
    if (app?.viewer?.s?.M && !doc.getElementById('time').hidden) break
    const bad = doc?.getElementById('err'); if (bad && !bad.hidden) { tell.textContent = bad.textContent; return }
  }
  ready = true; steps.forEach((b, i) => { b.disabled = false; b.onclick = () => go(i) }); await wait(300); if (f.isConnected) go(0)
}
const leave = () => history.state?.demo ? history.back() : end()
addEventListener('popstate', () => { if (box.classList.contains('full')) end() })
$('begin').onclick = begin; $('close').onclick = leave
$('back').onclick = () => ready && at && go(at - 1); $('next').onclick = () => { if (ready) at === STEPS.length - 1 ? leave() : go(at + 1) }
$('try').onclick = e => { if (phone.matches) { e.preventDefault(); begin() } }
