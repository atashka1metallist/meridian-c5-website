// Meridian C5: intro, menu, inquiry forms and insight filters. No dependencies.
(function () {
  // Opening animation: end it after it has played, or at once on a click or key press.
  var root = document.documentElement;
  var intro = document.getElementById('intro');
  if (intro && root.classList.contains('intro-on')) {
    var endIntro = function () { root.classList.remove('intro-on'); };
    setTimeout(endIntro, 2450);
    intro.addEventListener('click', endIntro);
    document.addEventListener('keydown', endIntro, { once: true });
  }

  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('nav');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      toggle.textContent = open ? 'Close' : 'Menu';
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) toggle.click();
    });
  }

  // Inquiry forms post to the host's form service (Netlify Forms, which also filters spam;
  // bot-field is a honeypot). The GitHub Pages preview has no form service, so nothing is sent there.
  document.querySelectorAll('form.inquiry').forEach(function (form) {
    var status = form.querySelector('.form-status');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var first = null;
      form.querySelectorAll('[required]').forEach(function (el) {
        var err = document.getElementById(el.id + '-err');
        var v = el.value.trim();
        var bad = !v || (el.type === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v));
        el.setAttribute('aria-invalid', bad ? 'true' : 'false');
        if (err) err.textContent = bad ? err.getAttribute('data-msg') : '';
        if (bad && !first) first = el;
      });
      if (first) { first.focus(); return; }
      status.className = 'form-status';
      if (/github\.io$/.test(location.hostname)) {
        status.textContent = 'Preview only: forms are switched on when the site goes live. Nothing was sent.';
        return;
      }
      var btn = form.querySelector('button[type=submit]');
      btn.disabled = true;
      status.textContent = 'Sending...';
      fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams(new FormData(form)).toString() })
        .then(function (r) {
          if (!r.ok) throw new Error(r.status);
          form.reset();
          status.className = 'form-status ok';
          status.textContent = 'Thank you. Your message has reached the Meridian C5 team, and we will reply by email.';
        })
        .catch(function () {
          status.className = 'form-status bad';
          status.textContent = 'Sorry, the message could not be sent. Please try again, or write to info@meridianc5.com.';
        })
        .then(function () { btn.disabled = false; });
    });
  });

  // contacts.html?type=owner etc. preselects the reason for contacting us
  var type = document.getElementById('c-type');
  if (type) {
    var want = new URLSearchParams(location.search).get('type');
    if (want && type.querySelector('option[value="' + want + '"]')) type.value = want;
    var note = document.querySelector('.owner-note');
    var sync = function () { note.hidden = type.value !== 'owner'; };
    type.addEventListener('change', sync);
    sync();
  }

  // Insights filters: content type, topic and free-text search; insights.html?cat=... preselects a type
  var filters = document.getElementById('filters');
  if (filters) {
    var posts = document.querySelectorAll('.posts .post');
    var cat = new URLSearchParams(location.search).get('cat') || '';
    var tag = document.getElementById('f-tag');
    var q = document.getElementById('f-q');
    var chips = filters.querySelectorAll('.chips button');
    var apply = function () {
      var shown = 0;
      var words = q.value.trim().toLowerCase();
      chips.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-cat') === cat ? 'true' : 'false'); });
      posts.forEach(function (p) {
        var ok = (!cat || p.getAttribute('data-cat') === cat) &&
          (!tag.value || p.getAttribute('data-tags').split('|').indexOf(tag.value) >= 0) &&
          (!words || p.getAttribute('data-search').indexOf(words) >= 0);
        p.hidden = !ok;
        if (ok) shown++;
      });
      document.getElementById('f-none').hidden = shown > 0;
    };
    chips.forEach(function (b) { b.addEventListener('click', function () { cat = b.getAttribute('data-cat'); apply(); }); });
    tag.addEventListener('change', apply);
    q.addEventListener('input', apply);
    apply();
  }
})();
