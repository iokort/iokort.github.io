const input = document.querySelector('#query');
const empty = document.querySelector('#empty');
const count = document.querySelector('#count');
const grid = document.querySelector('#cards');
const pager = document.querySelector('#pager');
const position = document.querySelector('#position');
const prev = document.querySelector('#prev');
const next = document.querySelector('#next');
const normalize = value => value.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
const items = Array.from(grid.querySelectorAll('.project'), element => ({
  element,
  content: normalize(element.innerText + ' ' + element.dataset.terms)
}));
let matches = items;
let page = 0;
let capacity = 1;
let oneRow = false;

function render(first = page * capacity) {
  const style = getComputedStyle(grid);
  const columns = Number(style.getPropertyValue('--cols')) || 1;
  const size = oneRow ? columns : columns * (Number(style.getPropertyValue('--rows')) || 1);
  page = Math.floor(first / size);
  capacity = size;
  const pages = Math.ceil(matches.length / size);
  page = Math.min(page, Math.max(0, pages - 1));
  const visible = matches.slice(page * size, (page + 1) * size);
  for (const item of items) item.element.hidden = !visible.includes(item);
  grid.style.setProperty('--shown', Math.max(1, Math.min(visible.length, columns)));
  grid.hidden = !visible.length;
  empty.hidden = visible.length > 0;
  count.textContent = String(matches.length);
  pager.hidden = pages < 2;
  position.textContent = (page + 1) + ' / ' + pages;
  prev.disabled = page === 0;
  next.disabled = page + 1 >= pages;
  if (size > columns && document.documentElement.scrollHeight > window.innerHeight) {
    oneRow = true;
    render(first);
  }
}

function search() {
  const terms = normalize(input.value).trim().split(/\s+/);
  matches = items.filter(item => terms.every(term => item.content.includes(term)));
  page = 0;
  render();
}

document.querySelector('.search').hidden = items.length < 2;
input.addEventListener('input', search);
empty.querySelector('button').addEventListener('click', () => {
  input.value = '';
  search();
  input.focus();
});
prev.addEventListener('click', () => { page--; render(); });
next.addEventListener('click', () => { page++; render(); });
window.addEventListener('resize', () => {
  oneRow = false;
  render();
});
document.addEventListener('keydown', event => {
  if (event.key === '/' && !event.ctrlKey && !event.metaKey && !event.altKey && event.target !== input) {
    event.preventDefault();
    input.focus();
  }
});
search();
