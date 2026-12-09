// Meridian C5 — menu toggle and contact form. No dependencies.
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

  // The form has no server. It checks the fields, then opens the visitor's
  // own email app with a ready message to the address in data-to.
  var form = document.getElementById('contact-form');
  if (!form) return;
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var ok = true;
    var first = null;
    form.querySelectorAll('[required]').forEach(function (el) {
      var err = document.getElementById(el.id + '-err');
      var bad = !el.value.trim() || (el.type === 'email' && !/^\S+@\S+\.\S+$/.test(el.value.trim()));
      el.setAttribute('aria-invalid', bad ? 'true' : 'false');
      if (err) err.textContent = bad ? err.getAttribute('data-msg') : '';
      if (bad) { ok = false; first = first || el; }
    });
    if (!ok) { first.focus(); return; }
    var v = function (id) { return (document.getElementById(id).value || '').trim(); };
    var body = [
      'Name: ' + v('name'),
      'Organisation: ' + v('org'),
      'Email: ' + v('email'),
      'I am: ' + v('kind'),
      '',
      v('message')
    ].join('\n');
    var subject = 'Enquiry from ' + v('name') + (v('org') ? ', ' + v('org') : '');
    window.location.href = 'mailto:' + form.getAttribute('data-to') +
      '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
    document.getElementById('form-status').textContent =
      'Your email app should now open with the message ready to send. If it does not, write to ' + form.getAttribute('data-to') + '.';
  });
})();
