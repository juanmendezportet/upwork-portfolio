// Admin panel — auto-refresh and interactions

// Auto-refresh dashboard every 30 seconds
if (window.location.pathname === '/admin') {
    setInterval(() => {
        fetch('/api/stats')
            .then(r => r.json())
            .then(data => {
                // Could update KPIs dynamically here
                console.log('Stats refreshed:', data);
            })
            .catch(() => {});
    }, 30000);
}

// Relative time display
document.querySelectorAll('[data-time]').forEach(el => {
    const date = new Date(el.dataset.time);
    const now = new Date();
    const diff = Math.floor((now - date) / 1000);

    if (diff < 60) el.textContent = 'Just now';
    else if (diff < 3600) el.textContent = `${Math.floor(diff / 60)}m ago`;
    else if (diff < 86400) el.textContent = `${Math.floor(diff / 3600)}h ago`;
});
