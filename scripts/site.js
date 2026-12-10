(()=>{const root=document.documentElement;let saved;try{saved=localStorage.getItem('devlog-theme')}catch{}root.dataset.theme=saved||((matchMedia('(prefers-color-scheme: dark)').matches)?'dark':'light');document.querySelector('#theme')?.addEventListener('click',()=>{root.dataset.theme=root.dataset.theme==='dark'?'light':'dark';try{localStorage.setItem('devlog-theme',root.dataset.theme)}catch{}});
const menu = document.querySelector('.category-menu');
document.addEventListener('click', event => {
  if (menu?.open && !menu.contains(event.target)) menu.open = false;
});
document.addEventListener('keydown', event => {
  if (menu?.open && event.key === 'Escape') {
    menu.open = false;
    menu.querySelector('summary').focus();
  }
});
const buttons = [...document.querySelectorAll('[data-filter]')];
if (!buttons.length) return;
const cards = [...document.querySelectorAll('.post-card')];
const search = document.querySelector('#search');
function apply() {
  const requested = new URL(location.href).searchParams.get('category');
  const category = buttons.some(b => b.dataset.filter === requested) ? requested : 'all';
  const findevIntro = document.querySelector('#findev-intro');
  if (findevIntro) findevIntro.hidden = category !== 'FinDev';
  const query = search.value.trim().toLowerCase();
  let visible = 0;
  for (const card of cards) {
    card.hidden = (category !== 'all' && card.dataset.category !== category) ||
      !card.textContent.toLowerCase().includes(query);
    if (!card.hidden) visible++;
  }
  for (const button of buttons) button.setAttribute('aria-pressed', String(button.dataset.filter === category));
  const empty = document.querySelector('#no-results');
  empty.textContent = query ? '검색 결과가 없어요.' : '이 카테고리에 발행된 글이 아직 없어요.';
  empty.hidden = visible > 0;
}
for (const button of buttons) button.addEventListener('click', () => {
  const url = new URL(location.href);
  if (button.dataset.filter === 'all') url.searchParams.delete('category');
  else url.searchParams.set('category', button.dataset.filter);
  if (url.href !== location.href) history.pushState(null, '', url);
  apply();
});
search.addEventListener('input', apply);
window.addEventListener('popstate', apply);
apply();
})();
