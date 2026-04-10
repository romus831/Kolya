(function () {
  'use strict';

  var DEBOUNCE_MS = 550;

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

  function shouldSubmitSearchValue(val) {
    var trimmed = (val || '').trim();
    return trimmed.length !== 1;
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
      var debounced = debounce(function () {
        if (shouldSubmitSearchValue(qEl.value)) {
          submitForm();
        }
      }, DEBOUNCE_MS);
      qEl.addEventListener('input', debounced);
      qEl.addEventListener('search', function () {
        debounced();
      });
      qEl.addEventListener('blur', function () {
        if ((qEl.value || '').trim().length === 1) {
          submitForm();
        }
      });
    }
  }

  function refocusSearchIfNeeded() {
    var el = document.getElementById('id_filter_q');
    if (!el || el.tagName !== 'INPUT') return;
    var v = el.value || '';
    if (v.length === 0) return;
    el.focus();
    try {
      var len = v.length;
      el.setSelectionRange(len, len);
    } catch (e) {
      /* type=search */
    }
  }

  function boot() {
    init();
    refocusSearchIfNeeded();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
