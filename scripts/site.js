// Display verified aggregate counts only. Never substitute fabricated numbers.
(async()=>{
  const box = document.querySelector('#visitor-stats');
  if (!box) return;
  try {
    const response = await fetch('visitor-stats.json', {cache:'no-cache'});
    if (!response.ok) return;
    const data = await response.json();
    if (!Number.isSafeInteger(data.today) || !Number.isSafeInteger(data.total) ||
        data.today < 0 || data.total < data.today || data.total < 1 ||
        !/^\d{4}-\d{2}-\d{2}$/.test(data.date) || !/^\d{4}-\d{2}-\d{2}$/.test(data.since) || typeof data.updated !== 'string' || !Number.isFinite(Date.parse(data.updated))) return;
    const today = new Intl.DateTimeFormat('sv-SE',{timeZone:'Asia/Seoul'}).format(new Date());
    const dailyLabel = data.date === today ? '오늘 방문자' : data.date + ' 방문자';
    box.querySelector('#visitor-daily-label').textContent = dailyLabel;
    box.querySelector('#visitor-daily-count').textContent = data.today.toLocaleString('ko-KR') + '명';
    box.querySelector('#visitor-total-count').textContent = data.total.toLocaleString('ko-KR') + '명';
    box.querySelector('#visitor-stats-period').textContent = data.since + '부터';
    const updated = new Intl.DateTimeFormat('ko-KR', {
      timeZone: 'Asia/Seoul', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric'
    }).format(new Date(data.updated));
    box.querySelector('#visitor-stats-updated').textContent = updated + ' 갱신';
    box.hidden = false;
  } catch { /* No data, no counter. */ }
})();
// Optional analytics: no Google tag is loaded before explicit consent.
(()=>{
  const id = 'G-MYP2QD3DM5';
  const key = 'codegrain-analytics-consent';
  const allow = document.querySelector('#analytics-allow');
  const deny = document.querySelector('#analytics-deny');
  const status = document.querySelector('#analytics-status');
  if (!allow || !deny || !status) return;
  let choice = null;
  try { choice = localStorage.getItem(key); } catch {}
  let loaded = false;
  function start() {
    if (loaded || location.hostname !== 'codegrain-lab.github.io') return;
    loaded = true;
    window['ga-disable-' + id] = false;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function(){ window.dataLayer.push(arguments); };
    window.gtag('consent', 'default', {analytics_storage:'granted', ad_storage:'denied', ad_user_data:'denied', ad_personalization:'denied'});
    window.gtag('js', new Date());
    window.gtag('config', id, {allow_google_signals:false, allow_ad_personalization_signals:false, page_location:location.origin + location.pathname, page_referrer:document.referrer ? new URL(document.referrer).origin : ''});
    const tag = document.createElement('script');
    tag.async = true;
    tag.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
    document.head.appendChild(tag);
  }
  function show() {
    allow.hidden = choice === 'granted';
    deny.hidden = choice === 'denied';
    status.textContent = choice === 'granted' ? ' 방문 분석 허용됨' : choice === 'denied' ? ' 방문 분석 거부됨' : ' 선택 사항 · 개인정보 처리방침 참고';
  }
  function setChoice(value) {
    choice = value;
    try { localStorage.setItem(key, value); } catch {}
    if (value === 'granted') start();
    else {
      window['ga-disable-' + id] = true;
      if (loaded) {
        for (const cookie of document.cookie.split(';')) {
          const name = cookie.split('=')[0].trim();
          if (name === '_ga' || name.startsWith('_ga_')) {
            document.cookie = name + '=; Max-Age=0; Path=/';
            document.cookie = name + '=; Max-Age=0; Path=/; Domain=' + location.hostname;
          }
        }
        location.reload();
      }
    }
    show();
  }
  allow.addEventListener('click', () => setChoice('granted'));
  deny.addEventListener('click', () => setChoice('denied'));
  if (choice === 'granted') start();
  else window['ga-disable-' + id] = true;
  show();
})();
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
const listing = document.querySelector('#post-list');
if (!listing) return;
const buttons = [...listing.querySelectorAll('[data-filter]')];
const cards = [...listing.querySelectorAll('.post-card')];
const search = listing.querySelector('#search');
const pager = listing.querySelector('.pagination');
const pageButtons = pager.querySelector('.page-buttons');
const pageStatus = pager.querySelector('.page-status');
const mobile = matchMedia('(max-width: 760px)');

function changePage(page) {
  const url = new URL(location.href);
  if (page === 1) url.searchParams.delete('page');
  else url.searchParams.set('page', String(page));
  if (url.href !== location.href) history.pushState(null, '', url);
  apply();
  listing.scrollIntoView({block: 'start'});
}

function pageButton(label, page, disabled = false, current = false) {
  const button = document.createElement('button');
  button.type = 'button';
  button.textContent = label;
  button.disabled = disabled;
  if (current) button.setAttribute('aria-current', 'page');
  button.addEventListener('click', () => changePage(page));
  return button;
}

function apply() {
  const url = new URL(location.href);
  const requested = url.searchParams.get('category');
  const category = buttons.some(b => b.dataset.filter === requested) ? requested : 'all';
  const findevIntro = listing.querySelector('#findev-intro');
  if (findevIntro) findevIntro.hidden = category !== 'FinDev';
  const query = (search?.value || '').trim().toLowerCase();
  const matching = cards.filter(card =>
    (category === 'all' || card.dataset.category === category) &&
    card.textContent.toLowerCase().includes(query));
  const size = mobile.matches ? 4 : 6;
  const total = Math.max(1, Math.ceil(matching.length / size));
  const requestedPage = Number(url.searchParams.get('page') || 1);
  const page = Number.isSafeInteger(requestedPage) ? Math.min(total, Math.max(1, requestedPage)) : 1;
  if (page === 1) url.searchParams.delete('page');
  else url.searchParams.set('page', String(page));
  if (url.href !== location.href) history.replaceState(null, '', url);
  const visible = new Set(matching.slice((page - 1) * size, page * size));
  for (const card of cards) card.hidden = !visible.has(card);
  for (const button of buttons) button.setAttribute('aria-pressed', String(button.dataset.filter === category));
  const empty = listing.querySelector('#no-results');
  if (empty) {
    empty.textContent = query ? '검색 결과가 없어요.' : '이 카테고리에 발행된 글이 아직 없어요.';
    empty.hidden = matching.length > 0;
  }
  pager.hidden = total === 1;
  pageButtons.replaceChildren();
  pageStatus.textContent = `${page} / ${total} 페이지 · 총 ${matching.length}편`;
  if (total === 1) return;
  pageButtons.append(pageButton('이전', page - 1, page === 1));
  const first = Math.max(1, Math.min(page - 2, total - 4));
  const last = Math.min(total, first + 4);
  for (let n = first; n <= last; n++) {
    pageButtons.append(pageButton(String(n), n, false, n === page));
  }
  pageButtons.append(pageButton('다음', page + 1, page === total));
}

for (const button of buttons) button.addEventListener('click', () => {
  const url = new URL(location.href);
  if (button.dataset.filter === 'all') url.searchParams.delete('category');
  else url.searchParams.set('category', button.dataset.filter);
  url.searchParams.delete('page');
  if (url.href !== location.href) history.pushState(null, '', url);
  apply();
});
search?.addEventListener('input', () => {
  const url = new URL(location.href);
  url.searchParams.delete('page');
  history.replaceState(null, '', url);
  apply();
});
window.addEventListener('popstate', apply);
mobile.addEventListener('change', apply);
apply();
})();
