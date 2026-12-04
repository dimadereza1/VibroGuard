function generateSerialNumber() {
    const input = document.getElementById('id_serial_number');
    if (!input) return;
    const randomNum = Math.floor(1000 + Math.random() * 9000);
    const chars = 'ABCDEFGHJKLMNPQRSTUVWXYZ';
    const suffix = chars[Math.floor(Math.random() * chars.length)] + Math.floor(1 + Math.random() * 9);
    input.value = `SNS-2026-${randomNum}-${suffix}`;
}

function updateThemeButtonUI(theme) {
    const label = document.querySelector('#themeToggleBtn .theme-label');
    if (label) {
        label.textContent = theme === 'light' ? 'Темна' : 'Світла';
    }
}

function toggleTheme() {
    const html = document.documentElement;
    const current = html.getAttribute('data-theme') || 'dark';
    const next = current === 'dark' ? 'light' : 'dark';
    html.setAttribute('data-theme', next);
    localStorage.setItem('vibroguard-theme', next);
    updateThemeButtonUI(next);
    window.dispatchEvent(new CustomEvent('vibroguard:themechange', { detail: { theme: next } }));
}

document.addEventListener('DOMContentLoaded', function() {
    const current = document.documentElement.getAttribute('data-theme') || 'dark';
    updateThemeButtonUI(current);
});
