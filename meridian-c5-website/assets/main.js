// Meridian C5: menu, contact form and category filter. No dependencies.
(function () {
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

  // Contact form: posts to FormSubmit (data-endpoint), which emails info@meridianc5.com.
  // Success is shown only when FormSubmit answers success; until the address is activated it answers failure.
  var form = document.querySelector('form.inquiry');
  if (form) {
    var status = form.querySelector('.form-status');
    var btn = form.querySelector('button[type=submit]');
    var say = function (cls, text) { status.className = 'form-status ' + cls; status.textContent = text; };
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
      var data = {};
      new FormData(form).forEach(function (v, k) { data[k] = typeof v === 'string' ? v.trim() : v; });
      btn.disabled = true;
      say('', 'Sending...');
      fetch(form.getAttribute('data-endpoint'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        body: JSON.stringify(data)
      })
        .then(function (r) { return r.json().catch(function () { return {}; }); })
        .then(function (res) {
          if (String(res.success) !== 'true') throw new Error(res.message || 'not accepted');
          form.reset();
          say('ok', 'Thank you. Your inquiry has been sent to the Meridian C5 team, and we will reply by email.');
        })
        .catch(function () {
          say('bad', 'Sorry, your inquiry could not be sent. Please try again later, or write to info@meridianc5.com.');
        })
        .then(function () { btn.disabled = false; });
    });
  }

  // Insights & Updates: simple category filter
  var filters = document.getElementById('filters');
  if (filters) {
    var entries = document.querySelectorAll('.entries .entry');
    filters.addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      var cat = b.getAttribute('data-cat');
      filters.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      entries.forEach(function (el) { el.hidden = !!cat && el.getAttribute('data-cat') !== cat; });
    });
  }
})();
