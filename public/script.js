'use strict';

const $ = (s, root = document) => root.querySelector(s);
const $$ = (s, root = document) => [...root.querySelectorAll(s)];
const menu = $('.menu');
const nav = $('#navigation');
function setMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  menu.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  nav.classList.toggle('open', open);
}
menu.addEventListener('click', () => setMenu(!nav.classList.contains('open')));
document.addEventListener('click', (e) => {
  if (!menu.contains(e.target)) setMenu(false);
});
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && nav.classList.contains('open')) {
    setMenu(false);
    menu.focus();
  }
});
const strip = $('.skills');
for (let i = 0; i < 2; i++) strip.parentNode.append(strip.cloneNode(true));
for (let i = 0; i < 8; i++) $('.pads').append(document.createElement('span'));

const motion = $('#motion');
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
let paused = reduced.matches;
function setMotion(value) {
  paused = value;
  document.body.classList.toggle('paused', paused);
  motion.textContent = paused ? 'Play motion' : 'Pause motion';
  motion.setAttribute('aria-pressed', String(paused));
}
setMotion(paused);
motion.addEventListener('click', () => setMotion(!paused));
reduced.addEventListener('change', () => setMotion(reduced.matches));

// Each angle is a separate Cycles render, including the cable and its reflections.
const face = $('#beat');
const turn = $('#turn');
const scene = $('.scene');
const angles = new Array(25);
const frames = Array.from({ length: 25 }, (_, i) => 'media/turn/beat' + String(i).padStart(2, '0') + '.webp');
angles[12] = face;
let started = false;
function preload() {
  if (started) return;
  started = true;
  const queue = [];
  for (let i = 1; i <= 12; i++) queue.push(12 - i, 12 + i);
  const next = () => {
    if (!queue.length) return;
    const index = queue.shift();
    const image = new Image();
    image.onload = image.onerror = next;
    angles[index] = image;
    image.src = frames[index];
  };
  next();
  next();
  next();
}
if (!paused && !navigator.connection?.saveData) window.addEventListener('load', preload, { once: true });
function displayFrame(index) {
  const loaded = angles[index];
  if (loaded?.complete && loaded.naturalWidth && face.getAttribute('src') !== frames[index]) {
    face.src = frames[index];
  }
}
let pointer = null,
  swipeStart = 0,
  moved = false,
  spin = 0,
  last = 12,
  inView = true;
function aim(e) {
  if (paused) return;
  preload();
  const r = scene.getBoundingClientRect();
  const dx = Math.max(-1, Math.min(1, ((e.clientX - r.left) / r.width) * 2 - 1));
  const dy = ((e.clientY - r.top) / r.height) * 2 - 1;
  pointer = 12 + 12 * dx;
  scene.style.setProperty('--px', dx * 11 + 'px');
  scene.style.setProperty('--py', dy * 10 + 'px');
}
turn.addEventListener('pointerdown', (e) => {
  swipeStart = e.clientX;
  moved = false;
  turn.setPointerCapture(e.pointerId);
  aim(e);
});
turn.addEventListener('pointermove', (e) => {
  if (Math.abs(e.clientX - swipeStart) > 8 && e.buttons) moved = true;
  aim(e);
});
function reset() {
  pointer = null;
  scene.style.setProperty('--px', '0px');
  scene.style.setProperty('--py', '0px');
}
turn.addEventListener('pointerleave', reset);
turn.addEventListener('pointercancel', reset);
turn.addEventListener('click', (e) => {
  if (moved && e.detail) return;
  preload();
  if (paused) {
    last = last === 24 ? 0 : 24;
    angles[last]
      .decode()
      .then(() => displayFrame(last))
      .catch(() => {});
  } else {
    spin = performance.now();
  }
});
const observer = new IntersectionObserver(([entry]) => {
  inView = entry.isIntersecting;
});
observer.observe(scene);
function animate(now) {
  requestAnimationFrame(animate);
  if (paused || !inView || document.body.classList.contains('modal-open') || !started) return;
  const seconds = now * 0.001;
  let target = pointer ?? 12 + Math.sin(seconds * 1.05) * 3.7 + Math.sin(seconds * 1.8) * 1.1;
  if (spin && now - spin < 1400) target = 12 + 12 * Math.sin(((now - spin) / 1400) * Math.PI * 2);
  last += (target - last) * 0.14;
  displayFrame(Math.max(0, Math.min(24, Math.round(last))));
}
requestAnimationFrame(animate);

const filters = $$('[data-filter]');
filters.forEach((button) =>
  button.addEventListener('click', () => {
    filters.forEach((item) => item.setAttribute('aria-pressed', String(item === button)));
    for (const project of $$('.project')) {
      project.hidden = button.dataset.filter !== 'all' && project.dataset.kind !== button.dataset.filter;
    }
  }),
);

const dialog = $('dialog');
const viewer = $('#viewer');
const content = {
  beats: [
    'Pocket Beats',
    'Mix eight sounds with the pads or keys A S D F and J K L P. Your browser synthesizes every sound as you play.',
  ],
  palette: ['Chroma', 'Shuffle to find a color combination, then select any shade to copy its hex code.'],
  reel: [
    'Concept showreel',
    'Two editing studies set to an original beat. A quiet mountain escape gives way to the rush of the city at night.',
  ],
  escape: [
    'Off Grid',
    'A travel concept cut from still photographs. Slow camera moves open up the landscape, then short cuts pick up the pace.',
  ],
  afterhours: [
    'Night Shift',
    'An urban music edit concept. Neon signs, bold titles and quick cuts land on the beat.',
  ],
};
let audio;
function sound(index) {
  audio ??= new (window.AudioContext || window.webkitAudioContext)();
  if (audio.state !== 'running') audio.resume();
  const start = audio.currentTime;
  const envelope = audio.createGain();
  envelope.connect(audio.destination);
  const len = [0.38, 0.21, 0.09, 0.34, 0.58, 0.52, 0.66, 0.73][index];
  envelope.gain.setValueAtTime(0.001, start);
  envelope.gain.linearRampToValueAtTime(index === 2 ? 0.14 : 0.36, start + 0.006);
  envelope.gain.exponentialRampToValueAtTime(0.0001, start + len);
  if (index === 1 || index === 2) {
    const buffer = audio.createBuffer(1, Math.floor(audio.sampleRate * len), audio.sampleRate);
    const channel = buffer.getChannelData(0);
    for (let i = 0; i < channel.length; i++) channel[i] = Math.random() * 2 - 1;
    const noise = audio.createBufferSource();
    const filter = audio.createBiquadFilter();
    filter.type = 'highpass';
    filter.frequency.value = index === 1 ? 1000 : 6500;
    noise.buffer = buffer;
    noise.connect(filter).connect(envelope);
    noise.start(start);
    if (index === 2) return;
  }
  const oscillator = audio.createOscillator();
  oscillator.type = index === 4 || index === 6 ? 'triangle' : 'sine';
  oscillator.frequency.setValueAtTime([145, 180, 0, 580, 110, 261.63, 329.63, 392][index], start);
  if (index === 0 || index === 3)
    oscillator.frequency.exponentialRampToValueAtTime(index === 0 ? 42 : 245, start + 0.11);
  oscillator.connect(envelope);
  oscillator.start(start);
  oscillator.stop(start + len);
}
const keys = 'asdfjklp';
function setupBeats() {
  const pads = document.createElement('div');
  pads.className = 'instrument';
  ['Kick', 'Snare', 'Hi-hat', 'Pop', 'Bass', 'Pluck', 'Synth', 'Bell'].forEach((name, i) => {
    const pad = document.createElement('button');
    pad.className = 'pad';
    pad.innerHTML = name + '<small>' + keys[i].toUpperCase() + '</small>';
    pad.setAttribute('aria-keyshortcuts', keys[i]);
    pad.addEventListener('click', () => {
      sound(i);
      pad.classList.add('pressed');
      setTimeout(() => pad.classList.remove('pressed'), 140);
    });
    pads.append(pad);
  });
  viewer.append(pads);
}
dialog.addEventListener('keydown', (e) => {
  if (e.altKey || e.metaKey || e.ctrlKey || e.repeat || e.key.length !== 1) return;
  const index = keys.indexOf(e.key.toLowerCase());
  if (index >= 0) $$('.pad', viewer)[index]?.click();
});
function setupPalette() {
  viewer.innerHTML =
    '<div class="strips"></div><div class="palette-tools"><button class="pill primary">Shuffle colors</button><span role="status"></span></div>';
  const status = $('[role="status"]', viewer);
  function draw(colors) {
    status.textContent = '';
    const strips = $('.strips', viewer);
    strips.replaceChildren();
    for (const color of colors) {
      const swatch = document.createElement('button');
      swatch.style.backgroundColor = color;
      swatch.setAttribute('aria-label', 'Copy ' + color);
      swatch.innerHTML = '<b>' + color + '</b>';
      swatch.addEventListener('click', async () => {
        try {
          await navigator.clipboard.writeText(color);
          status.textContent = color + ' copied';
        } catch {
          status.textContent = 'Select and copy ' + color;
          const range = new Range();
          range.selectNodeContents(status.firstChild);
          range.setStart(status.firstChild, 16);
          getSelection().removeAllRanges();
          getSelection().addRange(range);
        }
      });
      strips.append(swatch);
    }
  }
  draw(['#6448F3', '#FFA6F1', '#FF5728', '#FFCA21', '#C9FA75']);
  $('.palette-tools button').addEventListener('click', () => {
    const h = Math.random() * 360;
    const context = document.createElement('canvas').getContext('2d');
    draw(
      [0, 29, 65, 165, 205].map((angle, i) => {
        context.fillStyle =
          'hsl(' + (angle + h) + ', ' + (65 + Math.random() * 31) + '%, ' + [42, 62, 78, 59, 37][i] + '%)';
        return context.fillStyle.toUpperCase();
      }),
    );
  });
}
function openProject(id) {
  $('#title').textContent = content[id][0];
  $('.explanation').textContent = content[id][1];
  viewer.replaceChildren();
  document.body.classList.add('modal-open');
  if (id === 'beats') setupBeats();
  else if (id === 'palette') setupPalette();
  else {
    const video = document.createElement('video');
    video.controls = true;
    video.playsInline = true;
    video.poster = 'media/' + id + '.webp';
    video.src = 'media/' + id + '.mp4';
    video.setAttribute('aria-label', content[id][0] + ' with instrumental music');
    viewer.append(video);
    video.play().catch(() => {
      /* The native play control remains available. */
    });
  }
  dialog.showModal();
}
$$('[data-project]').forEach((b) => b.addEventListener('click', () => openProject(b.dataset.project)));
$('.close').addEventListener('click', () => dialog.close());
dialog.addEventListener('click', (e) => {
  const r = dialog.getBoundingClientRect();
  if (
    e.target === dialog &&
    (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)
  )
    dialog.close();
});
dialog.addEventListener('close', () => {
  $('video', viewer)?.pause();
  viewer.replaceChildren();
  document.body.classList.remove('modal-open');
});

const form = $('form');
form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const btn = $('button', form);
  const status = $('.feedback');
  for (const field of $$('[required]', form)) {
    if (!field.value.trim()) {
      field.focus();
      status.textContent = 'Please fill in all fields.';
      return;
    }
  }
  btn.disabled = true;
  status.textContent = 'Sending…';
  try {
    const result = await fetch('/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams(new FormData(form)).toString(),
    });
    if (!result.ok) throw new Error('Could not send');
    form.reset();
    status.textContent = 'Message sent. Thanks for getting in touch!';
  } catch {
    status.textContent = 'Message could not be sent. Check your connection and try again.';
  } finally {
    btn.disabled = false;
  }
});
