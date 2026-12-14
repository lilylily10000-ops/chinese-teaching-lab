const searchInput = document.getElementById('toolSearch');
const clearButton = document.getElementById('clearSearch');
const cards = [...document.querySelectorAll('.tool-card')];
const filterButtons = [...document.querySelectorAll('.filter-button')];
const emptyState = document.getElementById('emptyState');
const toolCount = document.getElementById('toolCount');
const menuToggle = document.getElementById('menuToggle');
const mainNav = document.getElementById('mainNav');

let activeFilter = 'all';

function updateTools() {
  const keyword = searchInput.value.trim().toLocaleLowerCase();
  let visible = 0;
  cards.forEach(card => {
    const matchesKeyword = card.dataset.search.toLocaleLowerCase().includes(keyword);
    const matchesFilter = activeFilter === 'all' || card.dataset.category === activeFilter;
    const show = matchesKeyword && matchesFilter;
    card.hidden = !show;
    if (show) visible += 1;
  });
  emptyState.hidden = visible !== 0;
  toolCount.textContent = visible;
}

searchInput.addEventListener('input', updateTools);
clearButton.addEventListener('click', () => {
  searchInput.value = '';
  activeFilter = 'all';
  filterButtons.forEach(button => button.classList.toggle('active', button.dataset.filter === 'all'));
  updateTools();
  searchInput.focus();
});

filterButtons.forEach(button => {
  button.addEventListener('click', () => {
    activeFilter = button.dataset.filter;
    filterButtons.forEach(item => item.classList.toggle('active', item === button));
    updateTools();
  });
});

menuToggle.addEventListener('click', () => {
  const isOpen = mainNav.classList.toggle('open');
  menuToggle.setAttribute('aria-expanded', String(isOpen));
});

mainNav.querySelectorAll('a').forEach(link => {
  link.addEventListener('click', () => {
    mainNav.classList.remove('open');
    menuToggle.setAttribute('aria-expanded', 'false');
  });
});

updateTools();
