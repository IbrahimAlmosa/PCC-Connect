// Small helpers only. The site works without JavaScript.
(function () {
  var key = 'pcc_text';
  function setTextSize(size, save) {
    if (['normal', 'large', 'larger'].indexOf(size) < 0) { size = 'normal'; }
    document.documentElement.setAttribute('data-text-size', size);
    document.querySelectorAll('button[data-text-size]').forEach(function (button) {
      button.setAttribute('aria-pressed', button.getAttribute('data-text-size') === size ? 'true' : 'false');
    });
    if (save) { document.cookie = key + '=' + size + '; Path=/; Max-Age=31536000; SameSite=Lax'; }
  }
  var match = document.cookie.match(/(?:^|; )pcc_text=(normal|large|larger)/);
  setTextSize(match ? match[1] : 'normal', false);
  document.querySelectorAll('button[data-text-size]').forEach(function (button) {
    button.addEventListener('click', function () { setTextSize(button.getAttribute('data-text-size'), true); });
  });
  // Move keyboard and screen-reader focus to the error list when a form comes back with problems.
  var summary = document.getElementById('error-summary');
  if (summary) { summary.focus(); }
})();
