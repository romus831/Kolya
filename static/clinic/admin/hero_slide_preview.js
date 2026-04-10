(function () {
  'use strict';

  var root = document.getElementById('hero-slide-preview-root');
  if (!root) return;

  var img = document.getElementById('hero-slide-preview-img');
  var fileInput = document.getElementById('id_image');
  var clearInput = document.getElementById('id_image-clear');
  var fit = document.getElementById('id_image_fit');
  var posX = document.getElementById('id_image_pos_x');
  var posY = document.getElementById('id_image_pos_y');
  var zoom = document.getElementById('id_image_zoom');

  var lastObjectUrl = null;

  function parseInt10(el, fallback) {
    if (!el || el.value === '') return fallback;
    var n = parseInt(el.value, 10);
    return isNaN(n) ? fallback : n;
  }

  function applyStyles() {
    if (!img) return;
    var x = parseInt10(posX, 50);
    var y = parseInt10(posY, 100);
    var z = parseInt10(zoom, 100);
    x = Math.max(0, Math.min(100, x));
    y = Math.max(0, Math.min(100, y));
    z = Math.max(50, Math.min(200, z));
    img.style.objectFit = fit && fit.value ? fit.value : 'contain';
    img.style.objectPosition = x + '% ' + y + '%';
    img.style.transform = 'scale(' + z / 100 + ')';
    img.style.transformOrigin = x + '% ' + y + '%';
  }

  function revokeLastUrl() {
    if (lastObjectUrl) {
      URL.revokeObjectURL(lastObjectUrl);
      lastObjectUrl = null;
    }
  }

  function setSrcFromFile() {
    if (!img) return;
    revokeLastUrl();
    if (clearInput && clearInput.checked) {
      img.removeAttribute('src');
      return;
    }
    if (fileInput && fileInput.files && fileInput.files[0]) {
      lastObjectUrl = URL.createObjectURL(fileInput.files[0]);
      img.src = lastObjectUrl;
      return;
    }
    var saved = root.getAttribute('data-image-url');
    if (saved) {
      img.src = saved;
    } else {
      img.removeAttribute('src');
    }
  }

  function bind(el) {
    if (!el) return;
    el.addEventListener('input', applyStyles);
    el.addEventListener('change', applyStyles);
  }

  bind(fit);
  bind(posX);
  bind(posY);
  bind(zoom);

  if (fileInput) {
    fileInput.addEventListener('change', function () {
      setSrcFromFile();
      applyStyles();
    });
  }
  if (clearInput) {
    clearInput.addEventListener('change', function () {
      setSrcFromFile();
      applyStyles();
    });
  }

  setSrcFromFile();
  applyStyles();
})();
