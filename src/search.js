const input = document.querySelector('#query');
const empty = document.querySelector('#empty');
const count = document.querySelector('#count');
const normalize = value => value.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
const items = Array.from(document.querySelectorAll('.project'), element => ({
  element,
  content: normalize(element.innerText + ' ' + element.dataset.terms)
}));

function search() {
  const terms = normalize(input.value).trim().split(/\s+/);
  let visible = 0;
  for (const {element, content} of items) {
    element.hidden = !terms.every(term => content.includes(term));
    if (!element.hidden) visible++;
  }
  count.textContent = String(visible);
  empty.hidden = visible > 0;
}

document.querySelector('.search').hidden = false;
input.addEventListener('input', search);
empty.querySelector('button').addEventListener('click', () => {
  input.value = '';
  search();
  input.focus();
});
document.addEventListener('keydown', event => {
  if (event.key === '/' && !event.ctrlKey && !event.metaKey && !event.altKey && event.target !== input) {
    event.preventDefault();
    input.focus();
  }
});
search();
