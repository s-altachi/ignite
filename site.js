const themeControl = document.querySelector('[data-theme-toggle]');
const themeLabel = document.querySelector('[data-theme-label]');

function reflectTheme() {
  const dark = document.documentElement.dataset.theme === 'dark';
  themeControl?.setAttribute('aria-pressed', String(dark));
  if (themeLabel) themeLabel.textContent = dark ? 'Light mode' : 'Dark mode';
}
reflectTheme();
themeControl?.addEventListener('click', () => {
  const theme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  document.documentElement.dataset.theme = theme;
  try { localStorage.setItem('ignite-theme', theme); } catch { /* Session-only mode. */ }
  reflectTheme();
});

const menu = document.querySelector('[data-menu-toggle]');
menu?.addEventListener('click', () => {
  const menuLinks = document.getElementById(menu.getAttribute('aria-controls'));
  const open = menuLinks.classList.toggle('open');
  menu.setAttribute('aria-expanded', String(open));
  menu.textContent = open ? 'Close sections' : '☰  Sections';
});

document.querySelector('[data-copy-link]')?.addEventListener('click', async () => {
  const status = document.querySelector('[data-share-status]');
  const url = document.querySelector('link[rel=canonical]').href;
  try {
    await navigator.clipboard.writeText(url);
    status.textContent = 'Article link copied.';
  } catch {
    status.textContent = 'Copy the web address to share this article.';
  }
});

const search = document.querySelector('[data-search]');
if (search) {
  const query = search.elements.q;
  const category = search.elements.category;
  const cards = [...document.querySelectorAll('[data-result]')];
  const status = document.querySelector('[data-result-status]');
  const normalize = (value) => value.normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f]/g, '');
  function draw() {
    const tokens = normalize(query.value).trim().split(/\s+/).filter(Boolean);
    let count = 0;
    for (const card of cards) {
      const visible = (!category.value || card.dataset.category === category.value)
        && tokens.every((term) => normalize(card.dataset.keywords).includes(term));
      card.hidden = !visible;
      if (visible) count++;
    }
    status.textContent = count ? `${count} ${count === 1 ? 'story' : 'stories'}` : 'No stories match. Try another term or section.';
  }
  function loadSearch() {
    const params = new URLSearchParams(location.search);
    query.value = params.get('q') || '';
    const requested = params.get('category');
    category.value = [...category.options].some((option) => option.value === requested) ? requested : '';
    draw();
  }
  search.addEventListener('submit', (event) => {
    event.preventDefault();
    const url = new URL(location.href);
    url.search = new URLSearchParams([...new FormData(search)].filter(([, value]) => value)).toString();
    history.replaceState(null, '', url);
    draw();
  });
  category.addEventListener('change', () => search.requestSubmit());
  window.addEventListener('popstate', loadSearch);
  loadSearch();
}
