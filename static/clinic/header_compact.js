(function () {
  'use strict';

  /** Включить компакт / выключить — разный порог (гистерезис). */
  var SCROLL_COMPACT_ON = 160;
  var SCROLL_COMPACT_OFF = 24;

  var mqMobile = window.matchMedia('(max-width: 767px)');

  var header = document.querySelector('.site-header');
  var btn = document.querySelector('.site-header__menu-toggle');
  var panel = document.getElementById('site-header-nav-panel');
  var bar = document.querySelector('.site-header__bar');

  if (!header || !btn || !panel) return;

  /** Состояние компакта на десктопе (гистерезис только по scroll). */
  var desktopCompact = false;
  var scrollTicking = false;

  /** Скрытие всей шапки при прокрутке вниз (план: clinic-close-nav-dropdowns). */
  var lastScrollY = 0;
  var SCROLL_HIDE_DELTA = 8;
  var SCROLL_HIDE_MIN_Y = 72;
  var SCROLL_TOP_RESET = 24;

  function getScrollY() {
    return window.pageYOffset || document.documentElement.scrollTop || 0;
  }

  function applyScrollHide() {
    var y = getScrollY();
    var delta = y - lastScrollY;
    lastScrollY = y;

    if (mqMobile.matches && header.classList.contains('site-header--nav-open')) {
      header.classList.remove('site-header--scroll-hidden');
      return;
    }
    if (y < SCROLL_TOP_RESET) {
      header.classList.remove('site-header--scroll-hidden');
      return;
    }

    if (delta > SCROLL_HIDE_DELTA && y > SCROLL_HIDE_MIN_Y) {
      var wasHidden = header.classList.contains('site-header--scroll-hidden');
      if (!wasHidden) {
        window.dispatchEvent(new CustomEvent('clinic-close-nav-dropdowns', { bubbles: true }));
      }
      header.classList.add('site-header--scroll-hidden');
    } else if (delta < -SCROLL_HIDE_DELTA) {
      header.classList.remove('site-header--scroll-hidden');
    }
  }

  /** Один шаг гистерезиса по scrollY (только если не мобильный layout). */
  function stepDesktopCompactFromScroll() {
    if (mqMobile.matches) return;
    var y = getScrollY();
    if (!desktopCompact && y >= SCROLL_COMPACT_ON) {
      desktopCompact = true;
    } else if (desktopCompact && y <= SCROLL_COMPACT_OFF) {
      desktopCompact = false;
    }
  }

  /** После resize / смены breakpoint: без гистерезиса, чтобы не залипать. */
  function resetDesktopCompactForLayout() {
    if (mqMobile.matches) {
      desktopCompact = false;
    } else {
      desktopCompact = getScrollY() >= SCROLL_COMPACT_ON;
    }
  }

  function targetCompact() {
    return mqMobile.matches || desktopCompact;
  }

  /** Для кликов: мобильный layout или компакт на десктопе. */
  function isCompactNav() {
    return mqMobile.matches || desktopCompact;
  }

  function collectHeaderMetrics() {
    var topInner = header.querySelector('.site-header__top-inner');
    var brand = header.querySelector('.site-header__brand');
    var cta = header.querySelector('.btn-cta--header');
    var theme = header.querySelector('.theme-toggle');
    var toggleRect = btn.getBoundingClientRect();
    var brandRect = brand ? brand.getBoundingClientRect() : null;
    var ctaRect = cta ? cta.getBoundingClientRect() : null;
    var themeRect = theme ? theme.getBoundingClientRect() : null;
    return {
      viewportWidth: window.innerWidth,
      topInnerHeight: topInner ? Math.round(topInner.getBoundingClientRect().height) : null,
      isCompactClass: header.classList.contains('site-header--compact'),
      isNavOpenClass: header.classList.contains('site-header--nav-open'),
      toggleLeft: Math.round(toggleRect.left),
      brandLeft: brandRect ? Math.round(brandRect.left) : null,
      toggleBeforeBrand: !!(brandRect && toggleRect.left <= brandRect.left),
      toggleHeight: Math.round(toggleRect.height),
      ctaHeight: ctaRect ? Math.round(ctaRect.height) : null,
      themeHeight: themeRect ? Math.round(themeRect.height) : null
    };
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

  function syncDomCompact() {
    var next = targetCompact();
    var cur = header.classList.contains('site-header--compact');
    if (next === cur) {
      syncAria();
      if (mqMobile.matches) {
        // #region agent log
        fetch('http://127.0.0.1:7583/ingest/aa45be36-0c7a-482e-9ac4-4fa4fc5cce96',{method:'POST',headers:{'Content-Type':'application/json','X-Debug-Session-Id':'92d108'},body:JSON.stringify({sessionId:'92d108',runId:'ux-check-before-fix',hypothesisId:'H1-H3',location:'header_compact.js:syncDomCompact:no-change',message:'Mobile compact sync snapshot',data:collectHeaderMetrics(),timestamp:Date.now()})}).catch(()=>{});
        // #endregion
      }
      return;
    }
    header.classList.toggle('site-header--compact', next);
    if (!next) {
      header.classList.remove('site-header--nav-open');
      btn.setAttribute('aria-expanded', 'false');
    }
    syncAria();
    if (mqMobile.matches) {
      // #region agent log
      fetch('http://127.0.0.1:7583/ingest/aa45be36-0c7a-482e-9ac4-4fa4fc5cce96',{method:'POST',headers:{'Content-Type':'application/json','X-Debug-Session-Id':'92d108'},body:JSON.stringify({sessionId:'92d108',runId:'ux-check-before-fix',hypothesisId:'H1-H3',location:'header_compact.js:syncDomCompact:changed',message:'Mobile compact state changed',data:collectHeaderMetrics(),timestamp:Date.now()})}).catch(()=>{});
      // #endregion
    }
  }

  function applyScrollFrame() {
    if (!mqMobile.matches) {
      stepDesktopCompactFromScroll();
    }
    syncDomCompact();
  }

  function applyLayoutChange() {
    resetDesktopCompactForLayout();
    syncDomCompact();
    lastScrollY = getScrollY();
    header.classList.remove('site-header--scroll-hidden');
  }

  function onScroll() {
    if (!scrollTicking) {
      window.requestAnimationFrame(function () {
        applyScrollFrame();
        applyScrollHide();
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
    // #region agent log
    fetch('http://127.0.0.1:7583/ingest/aa45be36-0c7a-482e-9ac4-4fa4fc5cce96',{method:'POST',headers:{'Content-Type':'application/json','X-Debug-Session-Id':'92d108'},body:JSON.stringify({sessionId:'92d108',runId:'ux-check-before-fix',hypothesisId:'H4',location:'header_compact.js:menuClick:beforeToggle',message:'Menu toggle tapped',data:collectHeaderMetrics(),timestamp:Date.now()})}).catch(()=>{});
    // #endregion
    toggleNav();
    // #region agent log
    fetch('http://127.0.0.1:7583/ingest/aa45be36-0c7a-482e-9ac4-4fa4fc5cce96',{method:'POST',headers:{'Content-Type':'application/json','X-Debug-Session-Id':'92d108'},body:JSON.stringify({sessionId:'92d108',runId:'ux-check-before-fix',hypothesisId:'H4',location:'header_compact.js:menuClick:afterToggle',message:'Menu toggle result',data:collectHeaderMetrics(),timestamp:Date.now()})}).catch(()=>{});
    // #endregion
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
  window.addEventListener('resize', applyLayoutChange);
  if (typeof mqMobile.addEventListener === 'function') {
    mqMobile.addEventListener('change', applyLayoutChange);
  } else if (typeof mqMobile.addListener === 'function') {
    mqMobile.addListener(applyLayoutChange);
  }
  lastScrollY = getScrollY();
  applyLayoutChange();
})();
