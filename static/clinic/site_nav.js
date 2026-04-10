(function () {
  'use strict';

  var mq = window.matchMedia('(min-width: 768px)');

  function closeAll() {
    document.querySelectorAll('.nav-dropdown.is-open').forEach(function (dd) {
      dd.classList.remove('is-open');
      var b = dd.querySelector('.nav-dropdown__caret');
      if (b) {
        b.setAttribute('aria-expanded', 'false');
        if (document.activeElement === b) b.blur();
      }
    });
  }

  document.querySelectorAll('.nav-dropdown__caret').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      if (mq.matches) {
        e.preventDefault();
        return;
      }
      e.preventDefault();
      e.stopPropagation();
      var dd = btn.closest('.nav-dropdown');
      var open = !dd.classList.contains('is-open');
      closeAll();
      if (open) {
        dd.classList.add('is-open');
        btn.setAttribute('aria-expanded', 'true');
      }
    });
  });

  document.addEventListener('click', function (e) {
    if (mq.matches) return;
    if (e.target.closest && e.target.closest('.nav-dropdown')) return;
    closeAll();
  });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') closeAll();
  });

  function blurFocusInsideOthers(exceptDd) {
    document.querySelectorAll('.nav-dropdown').forEach(function (other) {
      if (other === exceptDd) return;
      var ae = document.activeElement;
      if (ae && other.contains(ae) && typeof ae.blur === 'function') {
        ae.blur();
      }
    });
  }

  var closeTimer;
  document.querySelectorAll('.nav-dropdown').forEach(function (dd) {
    dd.addEventListener('mouseenter', function () {
      if (!mq.matches) return;
      clearTimeout(closeTimer);
      closeAll();
      blurFocusInsideOthers(dd);
      dd.classList.add('is-open');
      var b = dd.querySelector('.nav-dropdown__caret');
      if (b) b.setAttribute('aria-expanded', 'true');
    });
    dd.addEventListener('mouseleave', function () {
      if (!mq.matches) return;
      closeTimer = setTimeout(function () {
        dd.classList.remove('is-open');
        var b = dd.querySelector('.nav-dropdown__caret');
        if (b) b.setAttribute('aria-expanded', 'false');
      }, 160);
    });
  });
})();
