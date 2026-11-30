/* Progressive enhancement for a static GitHub Pages site. No runtime dependencies. */
'use strict';

const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
const root = document.documentElement;
root.classList.add('js');

// Keep theme selection available even when browser storage is restricted.
const themeButton = $('.theme-toggle');
function syncTheme() {
  const light = root.dataset.theme === 'light';
  themeButton.setAttribute('aria-pressed', String(light));
  themeButton.setAttribute('aria-label', `Switch to ${light ? 'dark' : 'light'} theme`);
  $('meta[name="theme-color"]').content = light ? '#f3f2e9' : '#11120f';
}
themeButton.addEventListener('click', () => {
  root.dataset.theme = root.dataset.theme === 'light' ? 'dark' : 'light';
  try { localStorage.setItem('portfolio-theme', root.dataset.theme); } catch { /* Storage is optional. */ }
  syncTheme();
});
syncTheme();
$('#year').textContent = new Date().getFullYear();

// Mobile navigation, including keyboard dismissal and breakpoint changes.
const header = $('.header');
const menu = $('.menu-toggle');
const nav = $('.nav-links');
function closeMenu() {
  if (menu.getAttribute('aria-expanded') !== 'true') return;
  menu.setAttribute('aria-expanded', 'false');
  menu.setAttribute('aria-label', 'Open navigation');
  nav.classList.remove('is-open');
}
menu.addEventListener('click', () => {
  const open = menu.getAttribute('aria-expanded') !== 'true';
  menu.setAttribute('aria-expanded', String(open));
  menu.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
  nav.classList.toggle('is-open', open);
});
$$('a', nav).forEach(link => link.addEventListener('click', closeMenu));
for (const eventName of ['click', 'focusin']) {
  document.addEventListener(eventName, event => {
    if (!event.target.closest('.navigation')) closeMenu();
  });
}
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
    closeMenu();
    menu.focus();
  }
});

// Failed artwork leaves an explicit visual state rather than a broken image icon.
function watchImage(img) {
  const fail = () => img.classList.add('image-failed');
  img.addEventListener('error', fail);
  img.addEventListener('load', () => img.classList.remove('image-failed'));
  if (img.complete && img.currentSrc && !img.naturalWidth) fail();
}
$$('img[src]').forEach(watchImage);

// Native dialog supplies focus containment, Escape handling and inert background content.
const dialog = $('.image-dialog');
let lastArtwork;
$$('[data-image]').forEach(link => link.addEventListener('click', event => {
  if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey ||
      typeof dialog.showModal !== 'function') return;
  event.preventDefault();
  lastArtwork = link;
  const image = $('#dialog-image');
  const thumb = $('img', link);
  const error = $('.dialog-error');
  const original = $('#dialog-original');
  error.hidden = true;
  original.hidden = false;
  image.hidden = false;
  image.onerror = () => {
    error.hidden = false;
    original.hidden = true;
    image.hidden = true;
  };
  if (thumb) {
    const w = thumb.getAttribute('width');
    const h = thumb.getAttribute('height');
    if (w) image.setAttribute('width', w);
    if (h) image.setAttribute('height', h);
  }
  image.alt = link.dataset.alt || thumb?.alt || link.dataset.caption || 'Application screenshot';
  image.src = link.dataset.image;
  $('#image-caption').textContent = link.dataset.caption || '';
  original.setAttribute('href', link.getAttribute('href'));
  dialog.showModal();
  document.body.classList.add('modal-open');
}));
$('.dialog-close').addEventListener('click', () => dialog.close());
dialog.addEventListener('click', event => {
  const box = dialog.getBoundingClientRect();
  if (
    event.target === dialog &&
    (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom)
  ) {
    dialog.close();
  }
});
dialog.addEventListener('close', () => {
  document.body.classList.remove('modal-open');
  lastArtwork?.focus({ preventScroll: true });
});

// Move covers as the grid scrolls, or pin the gallery when there is space for a 3D view.
const motionQuery = matchMedia('(prefers-reduced-motion: reduce)');
const galleryQuery = matchMedia('(min-width: 740px) and (min-height: 570px) and (pointer: fine)');
const motionButton = $('.motion-toggle');
const gallery = $('.gallery');
const track = $('.gallery-track');
const stage = $('.gallery-stage');
const galleryGrid = $('.gallery-grid');
const cards = $$('.gallery-card');
const count = $('.gallery-count');
const hero = $('.hero');
const heroImage = $('.hero-visual img');
const cameraSlots = [
  { x: -.253, y: .045, width: .28 },
  { x: .245, y: -.22, width: .26 },
  { x: .045, y: .258, width: .27 },
  { x: .329, y: .264, width: .215 },
  { x: -.107, y: -.285, width: .23 }
];
const pointer = { x: 0, y: 0 };
let manuallyPaused = false;
try {
  manuallyPaused = localStorage.getItem('portfolio-motion') === 'paused';
} catch { /* Storage is optional. */ }
let galleryEnabled = false;

function clamp(value, min, max) {
  return Math.min(max, Math.max(min, value));
}

function updateGallery() {
  if (root.dataset.motion !== 'on') return;
  const trackRect = track.getBoundingClientRect();
  if (trackRect.bottom < 0 || trackRect.top > innerHeight) return;

  if (!galleryEnabled) {
    // Measure the stationary card so translating its cover never changes scroll progress.
    const distance = innerHeight * .5;
    const positions = cards.map(card => {
      const bounds = card.getBoundingClientRect();
      return clamp((bounds.top + bounds.height / 2 - distance) / distance, -1, 1);
    });
    const closest = Math.min(...positions.map(Math.abs));
    for (const [index, card] of cards.entries()) {
      const position = positions[index];
      card.style.setProperty('--cover-shift', `${position * -15}%`);
      card.toggleAttribute('data-current', Math.abs(position) === closest && closest < .65);
    }
    return;
  }

  const pinTop = Number.parseFloat(getComputedStyle(stage).top);
  const distance = trackRect.height - stage.offsetHeight;
  const progress = clamp((pinTop - trackRect.top) / distance, 0, 1);
  const phase = progress * (cards.length - 1);
  const active = Math.round(phase);
  const width = galleryGrid.clientWidth;
  const height = galleryGrid.clientHeight;
  const perspective = 950;

  for (const [index, card] of cards.entries()) {
    const slot = cameraSlots[index];
    // Approach and recede smoothly through the focal point in both scroll directions.
    const depth = Math.hypot(index - phase, .38) - .38;
    const z = 175 - depth * 180;
    const scale = perspective / (perspective - z);
    const spread = .76 + scale * .24;
    const aspectRatio = 1.53;
    const cardWidth = Math.min(410, width * slot.width, (height - 18) * aspectRatio / scale);
    const paddingX = Math.max(0, (width - cardWidth * scale) / 2 - 12);
    const paddingY = Math.max(0, (height - cardWidth * scale / aspectRatio) / 2 - 9);
    const x = clamp(width * slot.x * spread + pointer.x * (18 + z * .035), -paddingX, paddingX);
    const y = clamp(height * slot.y * spread + pointer.y * (13 + z * .023), -paddingY, paddingY);
    const opacity = 1 - depth * .11;
    card.style.setProperty('--card-width', `${cardWidth}px`);
    card.style.setProperty('--card-x', `${x / scale}px`);
    card.style.setProperty('--card-y', `${y / scale}px`);
    card.style.setProperty('--card-z', `${z}px`);
    card.style.setProperty('--card-opacity', opacity.toFixed(2));
    card.style.setProperty('--card-layer', String(15 - Math.round(depth * 3)));
    card.toggleAttribute('data-current', index === active);
  }

  gallery.style.setProperty('--gallery-progress', `${progress * 100}%`);
  const label = `${String(active + 1).padStart(2, '0')} / ${String(cards.length).padStart(2, '0')}`;
  if (count.textContent !== label) count.textContent = label;
}

stage.addEventListener('pointermove', event => {
  if (!galleryEnabled || event.pointerType !== 'mouse') return;
  const bounds = stage.getBoundingClientRect();
  pointer.x = ((event.clientX - bounds.left) / bounds.width - .5) * 2;
  pointer.y = ((event.clientY - bounds.top) / bounds.height - .5) * 2;
  requestScrollUpdate();
});
stage.addEventListener('pointerleave', () => {
  pointer.x = 0;
  pointer.y = 0;
  requestScrollUpdate();
});

// Reveal content when it enters the viewport. Content stays visible without script.
if ('IntersectionObserver' in window) {
  const reveals = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.classList.add('in-view');
      reveals.unobserve(entry.target);
    }
  }, { threshold: 0, rootMargin: '0px 0px -60px 0px' });
  $$('[data-reveal]').forEach(element => reveals.observe(element));
}

const trackedSections = $$('main > section[id]');
const sectionLinks = $$('a[href^="#"]', nav);
const backTop = $('.back-top');
let scrollPending = false;
let activeId;

function updateActiveSection() {
  let next = '';
  if (scrollY + innerHeight >= root.scrollHeight - 40) {
    next = trackedSections.at(-1).id;
  } else {
    const triggerY = Math.max(155, innerHeight * .28);
    for (const section of trackedSections) {
      if (section.getBoundingClientRect().top <= triggerY) next = section.id;
    }
  }
  if (next === activeId) return;
  activeId = next;
  for (const link of sectionLinks) {
    if (next && link.hash === `#${next}`) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  }
}

function updateScroll() {
  scrollPending = false;
  const max = root.scrollHeight - innerHeight;
  root.style.setProperty('--progress', `${max > 0 ? (scrollY / max) * 100 : 0}%`);
  backTop.classList.toggle('visible', scrollY > 700);
  if (root.dataset.motion === 'on' && scrollY < hero.offsetHeight) {
    heroImage.style.setProperty('--hero-shift', `${scrollY * .09}px`);
  }
  updateGallery();
  updateActiveSection();
}

function requestScrollUpdate() {
  if (scrollPending) return;
  scrollPending = true;
  requestAnimationFrame(updateScroll);
}

function syncMotion() {
  const paused = motionQuery.matches || manuallyPaused;
  const fontSize = Number.parseFloat(getComputedStyle(root).fontSize);
  const galleryFits = galleryQuery.matches && innerWidth >= 42 * fontSize &&
    innerHeight - header.offsetHeight >= Math.max(420, 25 * fontSize);
  galleryEnabled = galleryFits && !paused;
  root.dataset.motion = paused ? 'off' : 'on';
  root.classList.toggle('gallery-motion', galleryEnabled);
  motionButton.disabled = motionQuery.matches;
  motionButton.setAttribute('aria-pressed', String(paused));
  motionButton.textContent = motionQuery.matches ? 'Reduced motion' : manuallyPaused ? 'Resume motion' : 'Pause motion';
  updateScroll();
}

motionButton.addEventListener('click', () => {
  const previousTop = motionButton.getBoundingClientRect().top;
  manuallyPaused = !manuallyPaused;
  try {
    localStorage.setItem('portfolio-motion', manuallyPaused ? 'paused' : 'playing');
  } catch { /* Storage is optional. */ }
  syncMotion();
  scrollBy({ top: motionButton.getBoundingClientRect().top - previousTop, behavior: 'instant' });
});
motionQuery.addEventListener('change', syncMotion);
galleryQuery.addEventListener('change', syncMotion);
addEventListener('scroll', requestScrollUpdate, { passive: true });
addEventListener('resize', syncMotion);
addEventListener('hashchange', requestScrollUpdate);

// Enable smooth fragment scrolling only after an in-page link is activated.
let smoothScrollTimer;
document.addEventListener('click', event => {
  if (root.dataset.motion !== 'on' || event.defaultPrevented || event.button !== 0 ||
      event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  const link = event.target.closest('a[href^="#"]');
  if (!link || !document.getElementById(link.hash.slice(1))) return;
  clearTimeout(smoothScrollTimer);
  if (link.matches('.skip-link')) {
    root.classList.remove('smooth-jump');
    return;
  }
  root.classList.add('smooth-jump');
  smoothScrollTimer = setTimeout(() => root.classList.remove('smooth-jump'), 1200);
});

function syncHeader() {
  root.style.setProperty('--sticky-header-height', `${header.offsetHeight}px`);
  if (getComputedStyle(menu).display === 'none') closeMenu();
  syncMotion();
}
if ('ResizeObserver' in window) new ResizeObserver(syncHeader).observe(header);
syncHeader();

// Copy email action with visible feedback and screen-reader status announcement.
const copyButton = $('.copy-email');
const copyStatus = $('#copy-status');
let copyResetTimer;

async function copyText(value) {
  if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
    await navigator.clipboard.writeText(value);
    return;
  }
  const helper = document.createElement('textarea');
  helper.value = value;
  helper.setAttribute('readonly', '');
  helper.style.position = 'fixed';
  helper.style.opacity = '0';
  document.body.append(helper);
  helper.select();
  const ok = document.execCommand('copy');
  helper.remove();
  if (!ok) throw new Error('Clipboard unavailable');
}

if (copyButton) {
  const label = $('.copy-label', copyButton);
  const originalLabel = label.textContent;
  copyButton.addEventListener('click', async () => {
    const email = copyButton.dataset.email || 'ajitmauray@gmail.com';
    try {
      await copyText(email);
      clearTimeout(copyResetTimer);
      copyButton.classList.add('is-copied');
      label.textContent = 'Copied';
      if (copyStatus) copyStatus.textContent = `${email} copied to clipboard.`;
      copyResetTimer = setTimeout(() => {
        copyButton.classList.remove('is-copied');
        label.textContent = originalLabel;
        if (copyStatus) copyStatus.textContent = '';
      }, 2200);
    } catch {
      if (copyStatus) copyStatus.textContent = `Copy failed. Use ${email}.`;
    }
  });
}
