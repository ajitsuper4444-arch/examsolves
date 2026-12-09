// ExamSolves.in - Main JavaScript

function toggleMenu() {
    const menu = document.getElementById('mobileMenu');
    if (menu) menu.classList.toggle('open');
}

function toggleChapter(el) {
    const body = el.nextElementSibling;
    const toggle = el.querySelector('.chapter-toggle');
    if (body) {
        body.classList.toggle('open');
        if (toggle) toggle.classList.toggle('open');
    }
}

function toggleSolution(btn) {
    const box = btn.nextElementSibling;
    if (box) {
        box.classList.toggle('show');
        btn.textContent = box.classList.contains('show') ? '🔼 Hide Solution' : '✅ Show Solution';
    }
}

// Close mobile menu on outside click
document.addEventListener('click', function(e) {
    const menu = document.getElementById('mobileMenu');
    const btn = document.querySelector('.menu-btn');
    if (menu && btn && !menu.contains(e.target) && !btn.contains(e.target)) {
        menu.classList.remove('open');
    }
});
