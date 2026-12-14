const reader = document.querySelector('[data-reader]');
if (reader) {
  const image = reader.querySelector('[data-page-image]');
  const panel = reader.querySelector('.reader-canvas');
  const pageInput = reader.querySelector('[data-page]');
  const pageStatus = reader.querySelector('[data-page-status]');
  const zoomStatus = reader.querySelector('[data-zoom-status]');
  const [previous, next, zoomOut, fit, zoomIn, full] =
    ['prev', 'next', 'out', 'fit', 'in', 'full'].map((action) => reader.querySelector(`[data-action="${action}"]`));
  const total = Number(reader.dataset.pages);
  const pageUrl = (number) => `${reader.dataset.pageBase}page-${String(number).padStart(2, '0')}.webp`;
  const zoomLevels = [75, 100, 125, 150, 175, 200, 250];
  let zoom = 1;
  let page = 1;

  function goTo(value, syncUrl = true) {
    const requested = Math.round(Number(value));
    page = Number.isFinite(requested) ? Math.max(1, Math.min(total, requested)) : page;
    image.src = pageUrl(page);
    image.alt = `IGNITE magazine, original page ${page} of ${total}.`;
    pageInput.value = String(page);
    pageStatus.textContent = `of ${total}`;
    previous.disabled = page === 1;
    next.disabled = page === total;
    panel.scrollTo(0, 0);
    if (syncUrl) history.replaceState(null, '', `#page=${page}`);
    if (page < total) new Image().src = pageUrl(page + 1);
  }

  function setZoom(index) {
    zoom = Math.max(0, Math.min(zoomLevels.length - 1, index));
    const percent = zoomLevels[zoom];
    panel.style.setProperty('--page-width', `${percent}%`);
    zoomStatus.textContent = `${percent}%`;
    zoomOut.disabled = zoom === 0;
    zoomIn.disabled = zoom === zoomLevels.length - 1;
  }

  function readFragment() {
    const match = location.hash.match(/^#page=(\d+)$/);
    goTo(match?.[1] ?? 1, false);
  }

  function reflectFullscreen() {
    const expanded = document.fullscreenElement === reader || reader.classList.contains('full-window');
    full.textContent = expanded ? 'Exit full screen' : 'Full screen';
    full.setAttribute('aria-pressed', String(expanded));
  }

  pageInput.addEventListener('change', () => goTo(pageInput.value || page));
  previous.addEventListener('click', () => goTo(page - 1));
  next.addEventListener('click', () => goTo(page + 1));
  zoomOut.addEventListener('click', () => setZoom(zoom - 1));
  zoomIn.addEventListener('click', () => setZoom(zoom + 1));
  fit.addEventListener('click', () => setZoom(1));
  full.addEventListener('click', async () => {
    if (document.fullscreenElement === reader) {
      await document.exitFullscreen();
    } else if (reader.classList.contains('full-window')) {
      reader.classList.remove('full-window');
    } else {
      try {
        if (!reader.requestFullscreen) throw new Error('Full screen unavailable');
        await reader.requestFullscreen();
      } catch {
        reader.classList.add('full-window');
      }
    }
    reflectFullscreen();
  });
  document.addEventListener('fullscreenchange', reflectFullscreen);
  reader.addEventListener('keydown', (event) => {
    if (event.target === pageInput) return;
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      if (zoom > 1 || event.target === panel) return;
      event.preventDefault();
      goTo(page + (event.key === 'ArrowLeft' ? -1 : 1));
    }
    if (event.key === 'Escape') {
      reader.classList.remove('full-window');
      reflectFullscreen();
    }
  });
  window.addEventListener('hashchange', readFragment);
  image.addEventListener('error', () => {
    const error = reader.querySelector('[data-page-error]');
    error.hidden = false;
  });
  image.addEventListener('load', () => {
    reader.querySelector('[data-page-error]').hidden = true;
  });
  readFragment();
  setZoom(1);
}
