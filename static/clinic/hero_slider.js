(function () {
  'use strict';

  var AUTOPLAY_MS = 6000;
  var SWIPE_PX = 50;

  var root = document.querySelector('[data-hero-slider]');
  if (!root) return;

  var slides = [].slice.call(root.querySelectorAll('[data-hero-slide]'));
  if (slides.length < 2) return;

  var track = root.querySelector('.hero-slider__track');
  var btnPrev = root.querySelector('.hero-slider__btn--prev');
  var btnNext = root.querySelector('.hero-slider__btn--next');
  var tabs = [].slice.call(root.querySelectorAll('[data-hero-tab]'));
  var i = 0;
  var autoplayTimer = null;
  var hoverPaused = false;

  var reducedMotion =
    window.matchMedia &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  root.style.setProperty('--hero-n', String(slides.length));

  function applySlide() {
    root.style.setProperty('--hero-i', String(i));
    slides.forEach(function (el, j) {
      var on = j === i;
      el.classList.toggle('is-active', on);
      el.setAttribute('aria-hidden', on ? 'false' : 'true');
      if (tabs[j]) {
        tabs[j].classList.toggle('is-active', on);
        if (on) {
          tabs[j].setAttribute('aria-current', 'true');
        } else {
          tabs[j].removeAttribute('aria-current');
        }
      }
    });
  }

  function show(idx) {
    i = (idx + slides.length) % slides.length;
    applySlide();
    restartAutoplay();
  }

  function clearAutoplay() {
    if (autoplayTimer !== null) {
      clearTimeout(autoplayTimer);
      autoplayTimer = null;
    }
  }

  function restartAutoplay() {
    clearAutoplay();
    if (reducedMotion || hoverPaused) return;
    autoplayTimer = window.setTimeout(function tick() {
      show(i + 1);
    }, AUTOPLAY_MS);
  }

  tabs.forEach(function (tab, j) {
    tab.addEventListener('click', function () {
      show(j);
    });
  });

  if (btnPrev) btnPrev.addEventListener('click', function () { show(i - 1); });
  if (btnNext) btnNext.addEventListener('click', function () { show(i + 1); });

  root.addEventListener('mouseenter', function () {
    hoverPaused = true;
    clearAutoplay();
  });
  root.addEventListener('mouseleave', function () {
    hoverPaused = false;
    restartAutoplay();
  });
  root.addEventListener('focusin', function () {
    hoverPaused = true;
    clearAutoplay();
  });
  root.addEventListener('focusout', function () {
    hoverPaused = false;
    restartAutoplay();
  });

  var swipeStartX = null;
  var swipePointerId = null;

  function isInteractiveTarget(el) {
    if (!el || !el.closest) return false;
    return !!el.closest(
      'a, button, input, textarea, select, label, [role="button"]',
    );
  }

  function onSwipeStart(clientX, pointerId) {
    swipeStartX = clientX;
    swipePointerId = pointerId === undefined ? null : pointerId;
    clearAutoplay();
  }

  function onSwipeEnd(clientX, pointerId) {
    if (swipeStartX === null) return;
    if (pointerId !== undefined && swipePointerId !== null && pointerId !== swipePointerId) {
      return;
    }
    var d = clientX - swipeStartX;
    swipeStartX = null;
    swipePointerId = null;
    if (Math.abs(d) >= SWIPE_PX) {
      if (d < 0) show(i + 1);
      else show(i - 1);
    } else {
      restartAutoplay();
    }
  }

  function onSwipeCancel() {
    swipeStartX = null;
    swipePointerId = null;
    restartAutoplay();
  }

  if (window.PointerEvent && track) {
    track.addEventListener(
      'pointerdown',
      function (e) {
        if (e.pointerType === 'mouse' && e.button !== 0) return;
        if (isInteractiveTarget(e.target)) return;
        try {
          track.setPointerCapture(e.pointerId);
        } catch (err) {}
        onSwipeStart(e.clientX, e.pointerId);
      },
      { passive: true }
    );
    track.addEventListener(
      'pointerup',
      function (e) {
        try {
          track.releasePointerCapture(e.pointerId);
        } catch (err) {}
        onSwipeEnd(e.clientX, e.pointerId);
      },
      { passive: true }
    );
    track.addEventListener(
      'pointercancel',
      function (e) {
        try {
          track.releasePointerCapture(e.pointerId);
        } catch (err) {}
        onSwipeCancel();
      },
      { passive: true }
    );
  } else if (track) {
    track.addEventListener(
      'touchstart',
      function (e) {
        if (isInteractiveTarget(e.target)) return;
        if (!e.touches || !e.touches.length) return;
        onSwipeStart(e.touches[0].screenX);
      },
      { passive: true }
    );
    track.addEventListener(
      'touchend',
      function (e) {
        if (!e.changedTouches || !e.changedTouches.length) return;
        onSwipeEnd(e.changedTouches[0].screenX);
      },
      { passive: true }
    );
    track.addEventListener('touchcancel', onSwipeCancel, { passive: true });
  }

  applySlide();
  restartAutoplay();
})();
