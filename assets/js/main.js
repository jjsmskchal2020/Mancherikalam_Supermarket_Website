const page = document.documentElement;
const toggle = document.querySelector('#language');
function language(lang) {
  page.lang = lang === 'ml' ? 'ml' : 'en';
  toggle.textContent = page.lang === 'en' ? 'മലയാളം' : 'English';
  toggle.lang = page.lang === 'en' ? 'ml' : 'en';
  const chat = document.querySelector('#chat');
  if (chat) chat.href = chat.dataset.url + '?text=' + encodeURIComponent(
    page.lang === 'ml' ? 'നമസ്കാരം, ഒരു കാര്യം ചോദിക്കാനുണ്ട്.' : 'Hello, I have a question about the supermarket.');
}
if (toggle) {
  toggle.hidden = false;
  try { language(localStorage.getItem('sm-lang')); } catch { language('en'); }
  toggle.onclick = () => {
    language(toggle.lang);
    try { localStorage.setItem('sm-lang', page.lang); } catch {}
  };
}
const strip = document.querySelector('.photos');
if (strip) {
  const items = Array.from(strip.querySelectorAll('a'));
  const controls = document.querySelector('.controls');
  const viewer = document.querySelector('#viewer');
  const back = controls.querySelector('.prev');
  const forward = controls.querySelector('.next');
  controls.hidden = false;
  function updateControls() {
    back.disabled = strip.scrollLeft <= 1;
    forward.disabled = strip.scrollWidth - strip.scrollLeft <= strip.clientWidth + 1;
  }
  back.onclick = () => strip.scrollBy(-strip.clientWidth * .9, 0);
  forward.onclick = () => strip.scrollBy(strip.clientWidth * .9, 0);
  strip.addEventListener('scroll', updateControls);
  window.addEventListener('resize', updateControls);
  updateControls();

  if (viewer.showModal) {
    let current = 0;
    function show(index) {
      current = (index + items.length) % items.length;
      const item = items[current];
      viewer.querySelector('img').src = item.href;
      viewer.querySelector('.caption').textContent =
        item.innerText.trim() + ' · ' + (current + 1) + ' / ' + items.length;
    }
    items.forEach((item, index) => {
      item.onclick = event => {
        if (event.ctrlKey || event.metaKey || event.shiftKey) return;
        event.preventDefault();
        show(index);
        viewer.showModal();
      };
    });
    viewer.querySelector('.close').onclick = () => viewer.close();
    viewer.querySelector('.prev').onclick = () => show(current - 1);
    viewer.querySelector('.next').onclick = () => show(current + 1);
    viewer.onkeydown = event => {
      if (event.key === 'ArrowRight') show(current + 1);
      if (event.key === 'ArrowLeft') show(current - 1);
    };
    viewer.onclick = event => {
      if (event.target === viewer) viewer.close();
    };
  }
}
