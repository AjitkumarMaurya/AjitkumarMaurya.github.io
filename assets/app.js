/* Progressive enhancement for a static GitHub Pages site. No runtime dependencies. */
'use strict';

const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
const root = document.documentElement;
root.classList.add('js');

const themeButton = $('.theme-toggle');
const systemDark = matchMedia('(prefers-color-scheme: dark)');
const motionQuery = matchMedia('(prefers-reduced-motion: reduce)');
const motionButton = $('.motion-toggle');
const heroImage = $('.hero-visual img');
const header = $('.header');
const menu = $('.menu-toggle');
const nav = $('.nav-links');
let manuallyPaused = false;
let manuallySelectedTheme = false;
let copyResetTimer;
let copyAttempt = 0;
let themeTransitionTimer;
let lastArtwork;

try {
  manuallyPaused = localStorage.getItem('portfolio-motion') === 'paused';
  manuallySelectedTheme = ['light', 'dark'].includes(localStorage.getItem('portfolio-theme'));
} catch {
  /* Theme and motion remain available for the current page. */
}

function syncTheme() {
  const light = root.dataset.theme
    ? root.dataset.theme === 'light'
    : !systemDark.matches;

  themeButton.setAttribute('aria-pressed', String(light));
  themeButton.setAttribute('aria-label', `Switch to ${light ? 'dark' : 'light'} theme`);
  $('meta[name="theme-color"]').content = light ? '#F7F5F0' : '#13191E';
}

function disableThemeTransitions() {
  clearTimeout(themeTransitionTimer);
  root.classList.add('theme-transition-off');
  themeTransitionTimer = setTimeout(() => root.classList.remove('theme-transition-off'), 200);
}

themeButton.addEventListener('click', () => {
  disableThemeTransitions();
  root.dataset.theme = themeButton.getAttribute('aria-pressed') === 'true' ? 'dark' : 'light';
  manuallySelectedTheme = true;

  try {
    localStorage.setItem('portfolio-theme', root.dataset.theme);
  } catch {
    /* Storage is optional. */
  }

  syncTheme();
});

systemDark.addEventListener('change', () => {
  if (manuallySelectedTheme) return;
  disableThemeTransitions();
  syncTheme();
});

syncTheme();
$('#year').textContent = new Date().getFullYear();

function closeMenu(returnFocus = false) {
  if (menu.getAttribute('aria-expanded') !== 'true') return;
  menu.setAttribute('aria-expanded', 'false');
  menu.setAttribute('aria-label', 'Open navigation');
  nav.classList.remove('is-open');

  if (returnFocus) menu.focus();
}

menu.addEventListener('click', event => {
  const open = menu.getAttribute('aria-expanded') !== 'true';
  menu.setAttribute('aria-expanded', String(open));
  menu.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
  nav.classList.toggle('is-open', open);
  if (open && event.detail === 0) $('a', nav).focus();
});

$$('a', nav).forEach(link => link.addEventListener('click', () => closeMenu()));
document.addEventListener('click', event => {
  if (!event.target.closest('.navigation')) closeMenu();
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
    closeMenu(true);
  }
});

function watchImage(img) {
  const fail = () => img.classList.add('image-failed');
  img.addEventListener('error', fail);
  img.addEventListener('load', () => img.classList.remove('image-failed'));
  if (img.complete && img.currentSrc && !img.naturalWidth) fail();
}

$$('img[src]').forEach(watchImage);

const dialog = $('.image-dialog');
$$('[data-image]').forEach(link => link.addEventListener('click', event => {
  if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey ||
      typeof dialog.showModal !== 'function') return;

  event.preventDefault();
  lastArtwork = link;

  const image = $('#dialog-image');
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

  const thumbnail = $('img', link);
  image.alt = link.dataset.alt || thumbnail?.alt || link.dataset.caption || 'Application screenshot';
  image.src = link.dataset.image;
  $('#image-caption').textContent = link.dataset.caption || '';
  original.setAttribute('href', link.getAttribute('href'));
  dialog.showModal();
  document.body.classList.add('modal-open');
}));

$('.dialog-close').addEventListener('click', () => dialog.close());
dialog.addEventListener('click', event => {
  if (event.target !== dialog) return;
  const bounds = dialog.getBoundingClientRect();
  const outside = event.clientX < bounds.left || event.clientX > bounds.right ||
    event.clientY < bounds.top || event.clientY > bounds.bottom;
  if (outside) dialog.close();
});
dialog.addEventListener('close', () => {
  document.body.classList.remove('modal-open');
  lastArtwork?.focus({ preventScroll: true });
});

const trackedSections = $$('main > section[id]');
const sectionLinks = $$('a[href^="#"]', nav);
const backTop = $('.back-top');
let activeId;
let scrollPending = false;

function updateActiveSection() {
  let next = '';

  if (scrollY + innerHeight >= root.scrollHeight - 40) {
    next = trackedSections.at(-1)?.id || '';
  } else {
    const triggerY = Math.max(150, innerHeight * .28);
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
  updateActiveSection();
}

function requestScrollUpdate() {
  if (scrollPending) return;
  scrollPending = true;
  requestAnimationFrame(updateScroll);
}

function syncMotion() {
  const reduced = motionQuery.matches;
  const paused = reduced || manuallyPaused;

  root.dataset.motion = paused ? 'off' : 'on';
  if (paused) heroImage.classList.remove('entering');
  motionButton.disabled = reduced;
  motionButton.setAttribute('aria-pressed', String(paused));
  motionButton.textContent = reduced ? 'Reduced motion' : paused ? 'Resume motion' : 'Pause motion';
  updateScroll();
}

motionButton.addEventListener('click', () => {
  manuallyPaused = !manuallyPaused;

  try {
    localStorage.setItem('portfolio-motion', manuallyPaused ? 'paused' : 'playing');
  } catch {
    /* Storage is optional. */
  }

  syncMotion();
});

motionQuery.addEventListener('change', syncMotion);
window.addEventListener('scroll', requestScrollUpdate, { passive: true });
window.addEventListener('resize', syncMotion);
window.addEventListener('hashchange', requestScrollUpdate);

// Some engines restore the old scroll offset after focusing the fragment on reload or Back.
function alignRestoredFragment() {
  const target = document.getElementById(location.hash.slice(1));
  if (!target || !target.matches('[tabindex="-1"]')) return;
  requestAnimationFrame(() => requestAnimationFrame(() => {
    if (location.hash.slice(1) !== target.id) return;
    const top = target.getBoundingClientRect().top;
    if (top < header.offsetHeight - 1 || top >= innerHeight) {
      target.scrollIntoView({ block: 'start', behavior: 'instant' });
    }
  }));
}
window.addEventListener('pageshow', alignRestoredFragment);
window.addEventListener('popstate', alignRestoredFragment);

function syncHeader() {
  root.style.setProperty('--sticky-header-height', `${header.offsetHeight}px`);
  if (getComputedStyle(menu).display === 'none') closeMenu();
  syncMotion();
}

if ('ResizeObserver' in window) new ResizeObserver(syncHeader).observe(header);
syncHeader();

const copyButton = $('.copy-email');
const copyStatus = $('#copy-status');
const copyLabel = $('.copy-label', copyButton);
const originalLabel = copyLabel.textContent;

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
  const previousFocus = document.activeElement;
  try {
    helper.focus({ preventScroll: true });
    helper.select();
    if (!document.execCommand('copy')) throw new Error('Clipboard unavailable');
  } finally {
    if (document.activeElement === helper) previousFocus?.focus({ preventScroll: true });
    helper.remove();
  }
}

copyButton.addEventListener('click', async () => {
  const attempt = ++copyAttempt;
  clearTimeout(copyResetTimer);
  copyButton.classList.remove('is-copied');
  copyLabel.textContent = originalLabel;
  copyStatus.textContent = '';

  const email = copyButton.dataset.email || 'ajitmauray@gmail.com';

  try {
    await copyText(email);
    if (attempt !== copyAttempt) return;
    copyButton.classList.add('is-copied');
    copyLabel.textContent = 'Copied';
    copyStatus.textContent = `${email} copied to clipboard.`;
    copyResetTimer = setTimeout(() => {
      copyButton.classList.remove('is-copied');
      copyLabel.textContent = originalLabel;
      copyStatus.textContent = '';
    }, 2200);
  } catch {
    if (attempt !== copyAttempt) return;
    copyStatus.textContent = 'Copy failed. Select the email address below.';
  }
});

syncMotion();

async function showHeroImage() {
  try {
    await heroImage.decode();
  } catch {
    return;
  }
  if (root.dataset.motion !== 'on') return;
  heroImage.classList.add('entering');
  heroImage.addEventListener('animationend', () => heroImage.classList.remove('entering'), { once: true });
}

if (heroImage.complete) showHeroImage();
else heroImage.addEventListener('load', showHeroImage, { once: true });
