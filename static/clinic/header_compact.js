(function () {
  'use strict';

  /** Выше — включить компакт (полоса скрыта); ниже — выключить. Разный порог убирает «моргание» при смене высоты документа. */
  var SCROLL_COMPACT_ON = 120;
  var SCROLL_COMPACT_OFF = 40;
  var mqMobile = window.matchMedia('(max-width: 767px)');

  var header = document.querySelector('.site-header');
  var btn = document.querySelector('.site-header__menu-toggle');
  var panel = document.getElementById('site-header-nav-panel');
  var bar = document.querySelector('.site-header__bar');

  if (!header || !btn || !panel) return;

  var scrollTicking = false;

  function getScrollY() {
    return window.pageYOffset || document.documentElement.scrollTop || 0;
  }

  function computeCompact() {
    if (mqMobile.matches) {
      return true;
    }
    var y = getScrollY();
    var isCompact = header.classList.contains('site-header--compact');
    if (!isCompact) {
      return y > SCROLL_COMPACT_ON;
    }
    return y > SCROLL_COMPACT_OFF;
  }

  /** Для кликов: мобильный layout или уже включённый компакт (кнопка видна только тогда). */
  function isCompactNav() {
    return mqMobile.matches || header.classList.contains('site-header--compact');
  }

  function syncAria() {
    var compact = header.classList.contains('site-header--compact');
    var open = header.classList.contains('site-header--nav-open');
    if (bar) {
      if (compact) {
        bar.setAttribute('aria-hidden', 'true');
      } else {
        bar.removeAttribute('aria-hidden');
      }
    }
    if (compact && open) {
      panel.setAttribute('aria-hidden', 'false');
    } else {
      panel.setAttribute('aria-hidden', 'true');
    }
  }

  function setCompact() {
    var compact = computeCompact();
    header.classList.toggle('site-header--compact', compact);
    if (!compact) {
      header.classList.remove('site-header--nav-open');
      btn.setAttribute('aria-expanded', 'false');
    }
    syncAria();
  }

  function onScroll() {
    if (!scrollTicking) {
      window.requestAnimationFrame(function () {
        setCompact();
        scrollTicking = false;
      });
      scrollTicking = true;
    }
  }

  function closeNav() {
    header.classList.remove('site-header--nav-open');
    btn.setAttribute('aria-expanded', 'false');
    syncAria();
  }

  function openNav() {
    header.classList.add('site-header--nav-open');
    btn.setAttribute('aria-expanded', 'true');
    syncAria();
  }

  function toggleNav() {
    if (header.classList.contains('site-header--nav-open')) {
      closeNav();
    } else {
      openNav();
    }
  }

  btn.addEventListener('click', function (e) {
    e.stopPropagation();
    if (!isCompactNav()) return;
    toggleNav();
  });

  document.addEventListener('click', function (e) {
    if (!header.classList.contains('site-header--nav-open') || !isCompactNav()) return;
    var t = e.target;
    if (t.closest && (t.closest('#site-header-nav-panel') || t.closest('.site-header__menu-toggle'))) {
      return;
    }
    closeNav();
  });

  panel.addEventListener('click', function (e) {
    var a = e.target.closest('a[href]');
    if (!a) return;
    if (a.closest('.nav-dropdown__caret')) return;
    var href = a.getAttribute('href') || '';
    if (href === '#' || href.indexOf('javascript:') === 0) return;
    closeNav();
  });

  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    if (!header.classList.contains('site-header--nav-open') || !isCompactNav()) return;
    closeNav();
    btn.focus();
  });

  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', setCompact);
  if (typeof mqMobile.addEventListener === 'function') {
    mqMobile.addEventListener('change', setCompact);
  } else if (typeof mqMobile.addListener === 'function') {
    mqMobile.addListener(setCompact);
  }
  setCompact();
})();
