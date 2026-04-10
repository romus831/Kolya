(function () {
  'use strict';

  function applyHashHighlight() {
    var h = window.location.hash;
    if (!h || h.length < 2) return;
    try {
      var el = document.querySelector(h);
      if (!el) return;
      var card = el.querySelector('.service-card');
      if (card) {
        card.classList.add('is-highlight');
      }
    } catch (e) {
      /* invalid selector */
    }
  }

  document.addEventListener('DOMContentLoaded', applyHashHighlight);
  window.addEventListener('hashchange', function () {
    document.querySelectorAll('.service-card.is-highlight').forEach(function (c) {
      c.classList.remove('is-highlight');
    });
    applyHashHighlight();
  });
})();
