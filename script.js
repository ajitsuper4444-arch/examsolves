// ExamSolves.in
function toggleMenu() {
  var m = document.getElementById('mobileMenu');
  if (m) m.classList.toggle('open');
}
function toggleSolution(btn) {
  var box = btn.nextElementSibling;
  if (!box) return;
  box.classList.toggle('show');
  btn.textContent = box.classList.contains('show') ? '🔼 Hide Solution' : '✅ Show Solution';
}
function toggleAll(btn) {
  var open = btn.dataset.open !== '1';
  document.querySelectorAll('.solution-box').forEach(function (b) {
    b.classList.toggle('show', open);
    var t = b.previousElementSibling;
    if (t) t.textContent = open ? '🔼 Hide Solution' : '✅ Show Solution';
  });
  btn.dataset.open = open ? '1' : '0';
  btn.textContent = open ? 'Hide all solutions' : 'Show all solutions';
}
document.addEventListener('click', function (e) {
  var m = document.getElementById('mobileMenu'), b = document.querySelector('.menu-btn');
  if (m && b && !m.contains(e.target) && !b.contains(e.target)) m.classList.remove('open');
  document.querySelectorAll('.search-results.open').forEach(function (r) {
    if (!r.parentNode.contains(e.target)) r.classList.remove('open');
  });
});

// Chapter search
(function () {
  var root = document.body.getAttribute('data-root') || '';
  var index = null, loading = null;
  function load() {
    if (index) return Promise.resolve(index);
    if (!loading) loading = fetch(root + 'search-index.json').then(function (r) { return r.json(); })
      .then(function (d) { index = d; return d; }).catch(function () { index = []; return index; });
    return loading;
  }
  function norm(s) { return s.toLowerCase().replace(/[^a-z0-9ऀ-ॿ ]/g, ' '); }
  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function attach(input, box) {
    if (!input || !box) return;
    var sel = -1;
    function render(q) {
      load().then(function (data) {
        var words = norm(q).split(/\s+/).filter(Boolean);
        if (!words.length) { box.classList.remove('open'); return; }
        var hits = data.filter(function (it) {
          var hay = norm(it.t + ' ' + it.s);
          return words.every(function (w) { return hay.indexOf(w) !== -1; });
        }).slice(0, 8);
        sel = -1;
        box.innerHTML = hits.length ? hits.map(function (it) {
          return '<a href="' + root + it.u + '"><span class="r-t">' + esc(it.t) + '</span><span class="r-s">' + esc(it.s) + '</span></a>';
        }).join('') : '<div class="r-none">No chapter found. Try another word.</div>';
        box.classList.add('open');
      });
    }
    input.addEventListener('focus', load);
    input.addEventListener('input', function () { render(input.value); });
    input.addEventListener('keydown', function (e) {
      var links = box.querySelectorAll('a');
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        if (!links.length) return;
        sel = (sel + (e.key === 'ArrowDown' ? 1 : -1) + links.length) % links.length;
        links.forEach(function (a, i) { a.classList.toggle('sel', i === sel); });
      } else if (e.key === 'Enter') {
        var target = links[sel >= 0 ? sel : 0];
        if (target) window.location.href = target.href;
      } else if (e.key === 'Escape') {
        box.classList.remove('open');
      }
    });
  }
  attach(document.getElementById('siteSearch'), document.getElementById('searchResults'));
  attach(document.getElementById('heroSearch'), document.getElementById('heroResults'));
})();
