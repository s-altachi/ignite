document.documentElement.classList.add('js');
try {
  const theme = localStorage.getItem('ignite-theme');
  if (theme === 'dark' || (!theme && matchMedia('(prefers-color-scheme: dark)').matches)) {
    document.documentElement.dataset.theme = 'dark';
  }
} catch {
  // Reading remains available when storage is restricted.
}
