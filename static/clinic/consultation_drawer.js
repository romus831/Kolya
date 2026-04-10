(function () {
  'use strict';

  var root = document.getElementById('consult-drawer');
  if (!root) return;

  var submitUrl = root.getAttribute('data-submit-url');
  var panel = root.querySelector('.consult-drawer__panel');
  var overlay = root.querySelector('.consult-drawer__overlay');
  var form = document.getElementById('consult-drawer-form');
  var successEl = document.getElementById('consult-drawer-success');
  var submitBtn = document.getElementById('consult-drawer-submit');
  var lastFocus = null;

  var FOCUSABLE =
    'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';

  function getCsrfToken() {
    var input = form && form.querySelector('[name="csrfmiddlewaretoken"]');
    if (input && input.value) return input.value;
    var m = document.cookie.match(/csrftoken=([^;]+)/);
    return m ? decodeURIComponent(m[1].trim()) : '';
  }

  function clearErrors() {
    root.querySelectorAll('.consult-drawer__error').forEach(function (el) {
      el.textContent = '';
      el.hidden = true;
    });
  }

  function showErrors(errors) {
    if (!errors) return;
    Object.keys(errors).forEach(function (key) {
      var el = root.querySelector('[data-error-for="' + key + '"]');
      if (!el) return;
      var msgs = errors[key];
      el.textContent = Array.isArray(msgs) ? msgs.join(' ') : String(msgs);
      el.hidden = false;
    });
  }

  function resetToForm() {
    if (form) {
      form.removeAttribute('hidden');
    }
    if (successEl) {
      successEl.hidden = true;
    }
    if (form) {
      form.reset();
    }
    clearErrors();
    if (submitBtn) {
      submitBtn.disabled = false;
    }
  }

  function openDrawer() {
    lastFocus = document.activeElement;
    resetToForm();
    root.classList.add('is-open');
    root.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
    var toFocus = panel.querySelector('.consult-drawer__close') || panel;
    window.setTimeout(function () {
      toFocus.focus();
    }, 50);
  }

  function closeDrawer() {
    root.classList.remove('is-open');
    root.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
    resetToForm();
    if (lastFocus && typeof lastFocus.focus === 'function') {
      try {
        lastFocus.focus();
      } catch (e) {}
    }
    lastFocus = null;
  }

  function getFocusable() {
    return [].slice.call(panel.querySelectorAll(FOCUSABLE)).filter(function (el) {
      return el.offsetParent !== null || el === panel;
    });
  }

  document.addEventListener('click', function (e) {
    var t = e.target;
    if (!t || !t.closest) return;
    var trigger = t.closest('[data-open-consultation]');
    if (trigger) {
      e.preventDefault();
      openDrawer();
      return;
    }
    if (t.closest('[data-close-consultation]')) {
      e.preventDefault();
      closeDrawer();
    }
  });

  document.addEventListener('keydown', function (e) {
    if (!root.classList.contains('is-open')) return;
    if (e.key === 'Escape') {
      e.preventDefault();
      closeDrawer();
      return;
    }
    if (e.key !== 'Tab' || !panel) return;
    var list = getFocusable();
    if (!list.length) return;
    var first = list[0];
    var last = list[list.length - 1];
    if (e.shiftKey) {
      if (document.activeElement === first) {
        e.preventDefault();
        last.focus();
      }
    } else {
      if (document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    }
  });

  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      clearErrors();
      if (!submitUrl) return;

      var name = (form.querySelector('[name="name"]') || {}).value || '';
      var phone = (form.querySelector('[name="phone"]') || {}).value || '';
      var consentEl = form.querySelector('[name="consent"]');
      var consent = !!(consentEl && consentEl.checked);

      if (submitBtn) submitBtn.disabled = true;

      fetch(submitUrl, {
        method: 'POST',
        credentials: 'same-origin',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': getCsrfToken(),
        },
        body: JSON.stringify({
          name: name.trim(),
          phone: phone.trim(),
          consent: consent,
        }),
      })
        .then(function (r) {
          return r.json().then(function (data) {
            return { ok: r.ok, status: r.status, data: data };
          });
        })
        .then(function (res) {
          if (res.ok && res.data && res.data.ok) {
            form.setAttribute('hidden', '');
            if (successEl) {
              successEl.hidden = false;
            }
            var msgBtn = successEl && successEl.querySelector('[data-close-consultation]');
            if (msgBtn) {
              window.setTimeout(function () {
                msgBtn.focus();
              }, 50);
            }
          } else {
            var err = (res.data && res.data.errors) || { __all__: ['Не удалось отправить'] };
            showErrors(err);
          }
        })
        .catch(function () {
          showErrors({ __all__: ['Ошибка сети. Попробуйте позже.'] });
        })
        .then(function () {
          if (submitBtn) submitBtn.disabled = false;
        });
    });
  }
})();
