// NAV SHADOW ON SCROLL
window.addEventListener('scroll', () => {
document.getElementById('mainNav')
.classList.toggle('scrolled', window.scrollY > 30);
});

// FAQ TOGGLE (if used)
function toggleFaq(trigger) {
const item = trigger.parentElement;
item.classList.toggle('open');
}

// PRODUCT FILTER
function filterProds(btn, cat) {
document.querySelectorAll('.ftab').forEach(b => b.classList.remove('active'));
btn.classList.add('active');

document.querySelectorAll('.prod-card').forEach(card => {
card.style.display = (cat === 'all' || card.dataset.cat === cat) ? '' : 'none';
});
}