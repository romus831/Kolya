(function () {
    var STORAGE_KEY = 'clinic-theme';

    function getStoredTheme() {
        try {
            return localStorage.getItem(STORAGE_KEY);
        } catch (e) {
            return null;
        }
    }

    function setStoredTheme(theme) {
        try {
            localStorage.setItem(STORAGE_KEY, theme);
        } catch (e) {}
    }

    function updateThemeColorMeta() {
        var meta = document.getElementById('meta-theme-color');
        if (!meta) return;
        meta.setAttribute(
            'content',
            currentTheme() === 'dark' ? '#1e2226' : '#fdfcfa',
        );
    }

    function applyTheme(theme) {
        var root = document.documentElement;
        if (theme === 'dark') {
            root.setAttribute('data-theme', 'dark');
        } else {
            root.removeAttribute('data-theme');
        }
        updateThemeColorMeta();
    }

    function currentTheme() {
        return document.documentElement.getAttribute('data-theme') === 'dark'
            ? 'dark'
            : 'light';
    }

    function updateToggleButton(btn) {
        if (!btn) return;
        var dark = currentTheme() === 'dark';
        btn.setAttribute('aria-pressed', dark ? 'true' : 'false');
        btn.setAttribute(
            'aria-label',
            dark ? 'Включить светлую тему' : 'Включить тёмную тему',
        );
        var label = btn.querySelector('.theme-toggle__label');
        if (label) {
            label.textContent = dark ? 'Светлая тема' : 'Тёмная тема';
        }
        var icon = btn.querySelector('.theme-toggle__icon');
        if (icon) {
            icon.textContent = dark ? '☀' : '☽';
        }
    }

    window.__clinicToggleTheme = function () {
        var next = currentTheme() === 'dark' ? 'light' : 'dark';
        applyTheme(next);
        setStoredTheme(next);
        updateToggleButton(document.querySelector('.theme-toggle'));
    };

    document.addEventListener('DOMContentLoaded', function () {
        updateThemeColorMeta();
        var btn = document.querySelector('.theme-toggle');
        if (btn) {
            btn.addEventListener('click', function () {
                window.__clinicToggleTheme();
            });
            updateToggleButton(btn);
        }
    });
})();
