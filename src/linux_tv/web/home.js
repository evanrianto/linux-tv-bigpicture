'use strict';
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const token = new URLSearchParams(location.search).get('t');
const withToken = path => `${path}?t=${encodeURIComponent(token)}`;
const ask = path => fetch(withToken('/' + path), { method: 'POST' }).catch(() => {});
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

const wall = $('#wall'), stage = $('#stage'), buttons = [$('#sleep'), $('#exit')];
let state = null, drawn = '';
// what the arrow keys are on: a tile, or a button in the strip below
const focus = { strip: false, tile: 0, button: 0 };

// the wall

function rowsFor(count) { return count <= 3 ? 1 : count <= 12 ? 2 : 3; }
const perRow = () => Math.max(1, Math.ceil(state.services.length / rowsFor(state.services.length)));

const shapes = {};
function iconFor(service, box) {
  const src = service.image ? withToken('/image/' + service.id) : service.icon && `/icons/${service.icon}.svg`;
  if (!src) return;
  box.className = `icon ${service.image ? 'image' : 'mask'}`;
  box.style.setProperty('--src', `url("${src}")`);
  // the same area for every icon, whatever its shape, so none looks bigger than the rest
  const size = ratio => { const k = Math.min(Math.sqrt(ratio), 2); box.style.setProperty('--w', `${5.2 * k}rem`); box.style.setProperty('--h', `${5.2 * k / ratio}rem`); };
  if (shapes[src]) return size(shapes[src]);
  const image = new Image();
  image.onload = () => { shapes[src] = image.naturalWidth / image.naturalHeight || 1; size(shapes[src]); };
  image.src = src;
}

function draw() {
  wall.replaceChildren();
  const width = perRow();
  state.services.forEach((service, i) => {
    if (i % width === 0) wall.append(Object.assign(document.createElement('div'), { className: 'row' }));
    const tile = Object.assign(document.createElement('button'), { className: 'tile', tabIndex: -1 });
    tile.innerHTML = '<div class="icon"></div><span class="name"></span><span class="open">Still open. Delete closes it</span>';
    tile.dataset.tile = i;
    tile.style.setProperty('--color', service.color);
    tile.style.setProperty('--text', service.text);
    $('.name', tile).textContent = service.name;
    iconFor(service, $('.icon', tile));
    wall.lastChild.append(tile);
  });
}

function render() {
  if (!state.services.length) focus.strip = true;
  focus.tile = Math.min(focus.tile, Math.max(0, state.services.length - 1));
  $$('.tile').forEach((tile, i) => {
    tile.classList.toggle('focus', !focus.strip && i === focus.tile);
    tile.classList.toggle('running', state.services[i].running);
  });
  $$('.row').forEach(row => row.classList.toggle('focus', !!$('.focus', row)));
  buttons.forEach((b, i) => b.classList.toggle('focus', focus.strip && i === focus.button));
  $('#notice').textContent = state.settings_error || state.message
    || (!navigator.onLine && 'No internet connection. Services won\'t load until it\'s back.')
    || (state.no_chrome && 'Google Chrome isn\'t installed. Most services need it to play video.')
    || (!state.services.length && 'There are no services to show. Add one to the settings file.') || '';
}

// opening: the tile grows to fill the screen, and going Home plays the same thing backwards

let motion = null, shown = null;
function raise(id) {
  const index = state.services.findIndex(s => s.id === id);
  if (shown === id || index < 0) return;
  shown = id;
  focus.strip = false; focus.tile = index; render();
  const service = state.services[index], tile = $$('.tile')[index].getBoundingClientRect();
  stage.style.setProperty('--color', service.color);
  stage.style.setProperty('--text', service.text);
  $('h1', stage).textContent = service.name;
  $('p', stage).textContent = `Press ${state.home_key} to come back Home`;
  $('.icon', stage).className = 'icon';
  iconFor(service, $('.icon', stage));
  stage.hidden = false;
  const inset = [tile.top, innerWidth - tile.right, innerHeight - tile.bottom, tile.left].map(v => `${Math.max(0, v)}px`).join(' ');
  if (motion) motion.cancel();
  motion = stage.animate([{ clipPath: `inset(${inset})` }, { clipPath: 'inset(0)' }],
    { duration: calm ? 1 : 380, easing: 'cubic-bezier(.3, .7, .1, 1)', fill: 'both' });
  motion.onfinish = () => { if (!shown) stage.hidden = true; };
}
function lower() {
  if (!shown) return;
  shown = null;
  motion.reverse();
}

// input

const clamp = (v, max) => Math.max(0, Math.min(max, v));
function move(key) {
  const count = state.services.length, width = perRow();
  const dx = { ArrowLeft: -1, ArrowRight: 1 }[key] || 0, dy = { ArrowUp: -1, ArrowDown: 1 }[key] || 0;
  if (focus.strip) {
    if (dx) focus.button = clamp(focus.button + dx, buttons.length - 1);
    if (dy < 0 && count) focus.strip = false;
  } else if (dx) {
    const start = focus.tile - focus.tile % width;
    focus.tile = start + clamp(focus.tile - start + dx, Math.min(width, count - start) - 1);
  } else {
    const next = focus.tile + dy * width, lastRow = Math.floor((count - 1) / width);
    if (next < 0) return;
    if (Math.floor(next / width) > lastRow) focus.strip = true;
    else focus.tile = Math.min(next, count - 1);
  }
  render();
}
function select() {
  if (focus.strip) return ask(buttons[focus.button].id);
  const service = state.services[focus.tile];
  raise(service.id);  // don't wait for the answer: the tile should move the moment Enter is pressed
  ask('open/' + service.id);
}
function back() {
  if (shown) { ask('cancel'); lower(); }
  else { focus.strip = false; render(); if (state.message) ask('cancel'); }
}

let keyAt = -1e9, px = null, py = null;
addEventListener('keydown', e => {
  if (!state || e.ctrlKey || e.altKey || e.metaKey) return;
  keyAt = e.timeStamp;
  if (['Escape', 'Backspace', 'BrowserBack'].includes(e.key)) { e.preventDefault(); return back(); }
  if (shown) return;
  if (e.key.startsWith('Arrow')) { e.preventDefault(); move(e.key); }
  else if ((e.key === 'Enter' || e.key === ' ') && !e.repeat) { e.preventDefault(); select(); }
  else if (e.key === 'Delete' && !focus.strip && state.services[focus.tile].running) ask('close/' + state.services[focus.tile].id);
  else if (e.key === 'Tab') e.preventDefault();
});
function pointAt(target) {
  const tile = target.closest('.tile'), button = buttons.indexOf(target.closest('footer button'));
  if (tile) { focus.strip = false; focus.tile = +tile.dataset.tile; }
  else if (button >= 0) { focus.strip = true; focus.button = button; }
  else return false;
  render();
  return true;
}
addEventListener('mousemove', e => {
  // tiles sliding under a still pointer also fire this; only a pointer that really moved may take focus
  const moved = px !== null && Math.hypot(e.clientX - px, e.clientY - py) > 2;
  if (px !== null && !moved) return;
  px = e.clientX; py = e.clientY;
  if (moved && state && !shown && e.timeStamp - keyAt > 600) pointAt(e.target);
});
addEventListener('click', e => { if (state && !shown && pointAt(e.target)) select(); });
addEventListener('contextmenu', e => e.preventDefault());

// keeping up with the launcher

const events = new EventSource(withToken('/events'));
events.onmessage = e => {
  state = JSON.parse(e.data);
  const design = JSON.stringify([state.services.map(({ running, ...rest }) => rest), state.text_size]);
  if (design !== drawn) {
    drawn = design;
    document.documentElement.style.setProperty('--size', state.text_size);
    draw();
  }
  render();
  const id = state.opening || state.current;
  id ? raise(id) : lower();
};
addEventListener('online', () => state && render());
addEventListener('offline', () => state && render());

function tick() {
  $('#clock').textContent = new Date().toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
}
tick();
setInterval(tick, 1000);
