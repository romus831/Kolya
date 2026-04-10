(function () {
  'use strict';

  function debounce(fn, ms) {
    var t = null;
    return function () {
      var ctx = this;
      var args = arguments;
      clearTimeout(t);
      t = setTimeout(function () {
        fn.apply(ctx, args);
      }, ms);
    };
  }

  function init() {
    var form = document.getElementById('service-list-filter');
    if (!form || form.method.toLowerCase() !== 'get') return;

    var branchEl = form.querySelector('select[name="branch"]');
    var qEl = form.querySelector('input[name="q"]');

    function submitForm() {
      if (typeof form.requestSubmit === 'function') {
        form.requestSubmit();
      } else {
        form.submit();
      }
    }

    if (branchEl) {
      branchEl.addEventListener('change', submitForm);
    }

    if (qEl) {
      var debounced = debounce(submitForm, 350);
      qEl.addEventListener('input', debounced);
      qEl.addEventListener('search', function () {
        debounced();
      });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
