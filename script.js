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
function toggleKP(btn) {
  var box = document.getElementById('kpBox');
  if (!box) return;
  var open = box.classList.toggle('kp-open');
  btn.textContent = open ? 'Hide' : 'Show on this page';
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
function filterQs(btn, which) {
  var bar = btn.closest('.yr-filter-bar');
  if (bar) bar.querySelectorAll('.yr-filter-btn').forEach(function (b) { b.classList.remove('active'); });
  btn.classList.add('active');
  var scope = (bar && bar.closest('.question-list')) || document;
  scope.querySelectorAll('.question-card[data-year]').forEach(function (c) {
    var show = which === 'all' || (which === 'recurring' ? c.dataset.recurring === '1' : c.dataset.year === which);
    c.style.display = show ? '' : 'none';
  });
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

// Chapter-end quiz player. Reads the chapter's own verified questions (embedded as JSON by build.py) —
// MCQs are auto-graded; Short/Long Answer questions use reveal-then-self-mark. No answers are invented
// or scored on a server; everything happens in the browser.
function startChapterQuiz(btn) {
  var box = btn.closest('.quiz-box');
  var qs = JSON.parse(box.querySelector('.quiz-data').textContent);
  var player = box.querySelector('.quiz-player');
  btn.style.display = 'none';
  player.style.display = 'block';
  var idx = 0, correct = 0;

  function render() {
    var q = qs[idx];
    var html = '<div class="quiz-progress">Question ' + (idx + 1) + ' of ' + qs.length + '</div>';
    html += '<div class="quiz-q-text">' + q.q + '</div>';
    if (q.o) {
      html += '<div class="quiz-opts">' + q.o.map(function (opt, i) {
        return '<label class="quiz-opt"><input type="radio" name="qzopt"' + ' value="' + i + '"> <span>' + opt + '</span></label>';
      }).join('') + '</div><button type="button" class="btn btn-primary quiz-check-btn">Check Answer</button>';
    } else {
      html += '<button type="button" class="btn btn-primary quiz-reveal-btn">Reveal Answer</button>';
    }
    html += '<div class="quiz-feedback"></div><div class="quiz-nav"></div>';
    player.innerHTML = html;
    if (q.o) player.querySelector('.quiz-check-btn').addEventListener('click', function () { checkMCQ(q); });
    else player.querySelector('.quiz-reveal-btn').addEventListener('click', function () { revealAns(q); });
  }

  function checkMCQ(q) {
    var checked = player.querySelector('input[name=qzopt]:checked');
    var fb = player.querySelector('.quiz-feedback');
    if (!checked) { fb.textContent = 'Please select an option first.'; return; }
    var chosen = parseInt(checked.value, 10);
    var opts = player.querySelectorAll('.quiz-opt');
    opts.forEach(function (o, i) {
      if (i === q.correct) o.classList.add('opt-correct');
      else if (i === chosen) o.classList.add('opt-wrong');
    });
    if (chosen === q.correct) {
      correct++;
      fb.innerHTML = '<span class="feedback-correct">✅ Correct!</span>';
    } else {
      fb.innerHTML = '<span class="feedback-wrong">❌ Not quite — the correct answer is highlighted.</span>';
    }
    player.querySelectorAll('input[name=qzopt]').forEach(function (r) { r.disabled = true; });
    player.querySelector('.quiz-check-btn').style.display = 'none';
    showNav();
  }

  function revealAns(q) {
    var fb = player.querySelector('.quiz-feedback');
    fb.innerHTML = '<div class="quiz-answer">' + q.sol + '</div><div class="quiz-selfmark">' +
      '<button type="button" class="btn-ghost quiz-got-it">✅ I got it right</button> ' +
      '<button type="button" class="btn-ghost quiz-missed">❌ I need to review this</button></div>';
    player.querySelector('.quiz-reveal-btn').style.display = 'none';
    fb.querySelector('.quiz-got-it').addEventListener('click', function () {
      correct++;
      fb.querySelector('.quiz-selfmark').innerHTML = 'Marked: got it ✅';
      showNav();
    });
    fb.querySelector('.quiz-missed').addEventListener('click', function () {
      fb.querySelector('.quiz-selfmark').innerHTML = 'Marked: review again ❌';
      showNav();
    });
  }

  function showNav() {
    var nav = player.querySelector('.quiz-nav');
    var last = idx + 1 >= qs.length;
    nav.innerHTML = '<button type="button" class="btn btn-primary quiz-next-btn">' + (last ? 'See My Score' : 'Next →') + '</button>';
    nav.querySelector('.quiz-next-btn').addEventListener('click', function () {
      if (last) { finish(); } else { idx++; render(); }
    });
  }

  function finish() {
    var pct = Math.round(100 * correct / qs.length);
    player.innerHTML = '<div class="quiz-score"><h3>Your score: ' + correct + ' / ' + qs.length + ' (' + pct + '%)</h3>' +
      '<button type="button" class="btn btn-primary quiz-restart-btn">Retry Quiz</button></div>';
    player.querySelector('.quiz-restart-btn').addEventListener('click', function () {
      idx = 0; correct = 0; render();
    });
  }

  render();
}
