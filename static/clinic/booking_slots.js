(function () {
  'use strict';

  function qs(sel, root) {
    return (root || document).querySelector(sel);
  }

  /** Календарная дата YYYY-MM-DD → будний/выходной в локальном времени браузера. */
  function isWeekendYMD(ymd) {
    var p = String(ymd).split('-');
    if (p.length !== 3) {
      return false;
    }
    var d = new Date(
      parseInt(p[0], 10),
      parseInt(p[1], 10) - 1,
      parseInt(p[2], 10)
    );
    var wd = d.getDay();
    return wd === 0 || wd === 6;
  }

  function buildUrl(base, params) {
    const u = new URL(base, window.location.origin);
    Object.keys(params).forEach(function (k) {
      if (params[k] !== '' && params[k] != null) {
        u.searchParams.set(k, params[k]);
      }
    });
    return u.toString();
  }

  function init() {
    const form = qs('form[data-booking-slots-url]');
    const slotsUrl = form && form.getAttribute('data-booking-slots-url');
    const doctorsUrl = form && form.getAttribute('data-booking-doctors-url');
    const doctorEl = form && qs('select[name="doctor"]', form);
    const serviceEl = form && qs('select[name="service"]', form);
    const dateEl = form && qs('input[name="appointment_date"]', form);
    const slotEl = form && qs('#id_slot_start', form);
    const hintEl = form && qs('[data-booking-slots-hint]', form);
    if (!doctorEl || !serviceEl || !dateEl || !slotEl || !slotsUrl) {
      return;
    }

    const placeholder = [['', 'Сначала: услуга, врач и дата']];
    const loading = [['', 'Загрузка…']];
    const empty = [['', 'Нет свободных окон']];
    const errorMsg = [['', 'Ошибка загрузки — повторите']];

    function setOptions(rows) {
      slotEl.innerHTML = '';
      rows.forEach(function (pair) {
        const opt = document.createElement('option');
        opt.value = pair[0];
        opt.textContent = pair[1];
        slotEl.appendChild(opt);
      });
    }

    function setHint(text) {
      if (hintEl) {
        hintEl.textContent = text || '';
      }
    }

    function loadSlots() {
      const doctor = doctorEl.value;
      const service = serviceEl.value;
      const day = dateEl.value;
      if (!doctor || !service || !day) {
        setOptions(placeholder);
        setHint('Выберите услугу, врача и дату.');
        return;
      }
      if (isWeekendYMD(day)) {
        setOptions(empty);
        setHint('В выходные запись недоступна. Выберите будний день.');
        return;
      }
      setOptions(loading);
      setHint('');
      const url = buildUrl(slotsUrl, {
        doctor: doctor,
        service: service,
        date: day,
      });
      fetch(url, { method: 'GET', credentials: 'same-origin' })
        .then(function (r) {
          if (!r.ok) {
            throw new Error('bad status');
          }
          return r.json();
        })
        .then(function (data) {
          const slots = data.slots || [];
          if (!slots.length) {
            setOptions(empty);
            setHint('На выбранный день нет свободного времени.');
            return;
          }
          const opts = [['', 'Время']];
          slots.forEach(function (s) {
            opts.push([s.value, s.label]);
          });
          setOptions(opts);
          setHint('');
        })
        .catch(function () {
          setOptions(errorMsg);
          setHint('Повторите попытку или обновите страницу.');
        });
    }

    function rebuildDoctorOptions(doctors) {
      const prev = doctorEl.value;
      doctorEl.innerHTML = '';
      const emptyOpt = document.createElement('option');
      emptyOpt.value = '';
      emptyOpt.textContent = '---------';
      doctorEl.appendChild(emptyOpt);
      (doctors || []).forEach(function (d) {
        const o = document.createElement('option');
        o.value = String(d.id);
        o.textContent = d.label;
        doctorEl.appendChild(o);
      });
      if (
        prev &&
        Array.prototype.some.call(doctorEl.options, function (opt) {
          return opt.value === prev;
        })
      ) {
        doctorEl.value = prev;
      }
    }

    function loadDoctorsForService() {
      const service = serviceEl.value;
      if (!doctorsUrl) {
        loadSlots();
        return;
      }
      const url = service
        ? buildUrl(doctorsUrl, { service: service })
        : buildUrl(doctorsUrl, {});
      fetch(url, {
        method: 'GET',
        credentials: 'same-origin',
      })
        .then(function (r) {
          if (!r.ok) {
            throw new Error('bad');
          }
          return r.json();
        })
        .then(function (data) {
          rebuildDoctorOptions(data.doctors || []);
          loadSlots();
        })
        .catch(function () {
          rebuildDoctorOptions([]);
          loadSlots();
        });
    }


    doctorEl.addEventListener('change', loadSlots);
    serviceEl.addEventListener('change', loadDoctorsForService);
    dateEl.addEventListener('change', loadSlots);
    if (doctorEl.value && serviceEl.value && dateEl.value) {
      loadSlots();
    } else {
      setHint('Выберите услугу, врача и дату.');
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
