(function () {
  'use strict';

  var mq = window.matchMedia('(min-width: 768px)');

  function clearServiceBranchExpanded() {
    document
      .querySelectorAll('.nav-service-menu__branch-wrap.is-expanded')
      .forEach(function (w) {
        w.classList.remove('is-expanded');
      });
  }

  function closeAll() {
    clearServiceBranchExpanded();
    document.querySelectorAll('.nav-dropdown.is-open').forEach(function (dd) {
      dd.classList.remove('is-open');
      var b = dd.querySelector('.nav-dropdown__caret');
      if (b) {
        b.setAttribute('aria-expanded', 'false');
        if (document.activeElement === b) b.blur();
      }
    });
  }

  window.addEventListener('clinic-close-nav-dropdowns', function () {
    closeAll();
  });

  document.querySelectorAll('.nav-dropdown__caret').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.preventDefault();
      e.stopPropagation();
      var dd = btn.closest('.nav-dropdown');
      var wasOpen = dd.classList.contains('is-open');
      closeAll();
      if (!wasOpen) {
        dd.classList.add('is-open');
        btn.setAttribute('aria-expanded', 'true');
      }
    });
  });

  document.addEventListener('click', function (e) {
    if (e.target.closest && e.target.closest('.nav-dropdown')) return;
    closeAll();
  });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') closeAll();
  });

  /* Ветка «Услуги» (mega-menu): первый клик по названию раскрывает список, второй — переход по ссылке */
  document.addEventListener(
    'click',
    function (e) {
      if (!mq.matches) return;
      var wrap = e.target.closest('.site-header__bar .nav-service-menu__branch-wrap');
      if (!wrap) return;
      if (e.target.closest('.nav-service-menu__services')) return;
      if (!e.target.closest('a.nav-service-menu__branch')) return;
      if (wrap.classList.contains('is-expanded')) return;
      e.preventDefault();
      document
        .querySelectorAll('.site-header__bar .nav-service-menu__branch-wrap.is-expanded')
        .forEach(function (w) {
          if (w !== wrap) w.classList.remove('is-expanded');
        });
      wrap.classList.add('is-expanded');
    },
    true
  );
})();
