let currentUser = null;

async function api(url, options = {}) {
    try {
        const response = await fetch(url, {
            ...options,
            headers: { 'Content-Type': 'application/json', ...options.headers }
        });
        if (response.status === 401) { logout(); return null; }
        return await response.json();
    } catch (error) {
        showMessage(error.message, 'error');
        return null;
    }
}

function showMessage(text, type) {
    const container = document.getElementById('messageContainer');
    if (!container) return;
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    alert.textContent = text;
    container.appendChild(alert);
    setTimeout(() => alert.remove(), 5000);
}

async function checkAuth() {
    try {
        const response = await fetch('/api/me');
        if (response.ok) {
            loginSuccess(await response.json());
        } else {
            showLoginForm();
        }
    } catch (error) {
        showLoginForm();
    }
}

function showLoginForm() {
    document.getElementById('authModal').classList.remove('hidden');
    document.getElementById('mainContent').classList.add('hidden');
    document.getElementById('loginForm').classList.remove('hidden');
    document.getElementById('registerForm').classList.add('hidden');
    document.getElementById('authSubtitle').textContent = 'Система анализа веб-логов';
}

function showRegisterForm() {
    document.getElementById('authModal').classList.remove('hidden');
    document.getElementById('mainContent').classList.add('hidden');
    document.getElementById('loginForm').classList.add('hidden');
    document.getElementById('registerForm').classList.remove('hidden');
    document.getElementById('authSubtitle').textContent = 'Создайте новый аккаунт';
}

function loginSuccess(user) {
    currentUser = user;
    document.getElementById('currentUser').textContent = `👤 ${user.username}`;
    document.getElementById('authModal').classList.add('hidden');
    document.getElementById('mainContent').classList.remove('hidden');
    loadAll();
}

function logout() {
    currentUser = null;
    fetch('/api/logout', { method: 'POST' }).catch(() => {});
    showLoginForm();
    document.getElementById('loginForm').reset();
    document.getElementById('registerForm').reset();
    document.getElementById('loginError').textContent = '';
    document.getElementById('registerError').textContent = '';
}

// Login form
document.getElementById('loginForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const username = document.getElementById('loginUsername').value.trim();
    const password = document.getElementById('loginPassword').value;
    const loginError = document.getElementById('loginError');
    const submitBtn = e.target.querySelector('button[type="submit"]');
    
    loginError.textContent = '';
    loginError.style.display = 'none';
    submitBtn.classList.add('loading');
    submitBtn.disabled = true;
    
    try {
        const response = await fetch('/api/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
        });
        const data = await response.json();
        
        if (response.ok && data.success) {
            loginSuccess(data.user);
        } else {
            loginError.textContent = data.error || 'Неверный логин или пароль';
            loginError.style.display = 'block';
        }
    } catch (error) {
        loginError.textContent = 'Ошибка подключения';
        loginError.style.display = 'block';
    } finally {
        submitBtn.classList.remove('loading');
        submitBtn.disabled = false;
    }
});

// Register form
document.getElementById('registerForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const username = document.getElementById('registerUsername').value.trim();
    const password = document.getElementById('registerPassword').value;
    const confirmPassword = document.getElementById('confirmPassword').value;
    const registerError = document.getElementById('registerError');
    const submitBtn = e.target.querySelector('button[type="submit"]');
    
    registerError.textContent = '';
    registerError.style.display = 'none';
    
    if (password !== confirmPassword) {
        registerError.textContent = 'Пароли не совпадают';
        registerError.style.display = 'block';
        return;
    }
    
    submitBtn.classList.add('loading');
    submitBtn.disabled = true;
    
    try {
        const response = await fetch('/api/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
        });
        const data = await response.json();
        
        if (response.ok && data.success) {
            loginSuccess(data.user);
            showMessage('Регистрация успешна!', 'success');
        } else {
            registerError.textContent = data.error || 'Ошибка регистрации';
            registerError.style.display = 'block';
        }
    } catch (error) {
        registerError.textContent = 'Ошибка подключения';
        registerError.style.display = 'block';
    } finally {
        submitBtn.classList.remove('loading');
        submitBtn.disabled = false;
    }
});

// Switch forms
document.getElementById('showRegister').addEventListener('click', (e) => {
    e.preventDefault();
    showRegisterForm();
});

document.getElementById('showLogin').addEventListener('click', (e) => {
    e.preventDefault();
    showLoginForm();
});

document.getElementById('logoutBtn').addEventListener('click', () => {
    if (confirm('Выйти из системы?')) logout();
});

// Load logs
async function loadLogs() {
    const params = new URLSearchParams({
        from: document.getElementById('fromDate').value || '',
        to: document.getElementById('toDate').value || '',
        ip: document.getElementById('ipFilter').value || document.getElementById('ipSelect').value || '',
        keyword: document.getElementById('keyword').value || ''
    });
    
    const logs = await api(`/api/logs?${params}`);
    if (!logs) return;
    
    const tbody = document.querySelector('#logsTable tbody');
    if (logs.length === 0) {
        tbody.innerHTML = '<tr class="empty-row"><td colspan="6">Нет данных</td></tr>';
    } else {
        tbody.innerHTML = logs.map(log => {
            let statusClass = 'status-2xx';
            if (log.status >= 300) statusClass = 'status-3xx';
            if (log.status >= 400) statusClass = 'status-4xx';
            if (log.status >= 500) statusClass = 'status-5xx';
            
            return `<tr>
                <td>${new Date(log.time).toLocaleString('ru-RU')}</td>
                <td>${log.ip}</td>
                <td>${log.method}</td>
                <td>${log.url}</td>
                <td><span class="status-badge ${statusClass}">${log.status}</span></td>
                <td>${log.size} bytes</td>
            </tr>`;
        }).join('');
    }
    
    document.getElementById('totalEntries').textContent = logs.length;
}

// Load top IPs
async function loadTopIps() {
    const params = new URLSearchParams({
        from: document.getElementById('fromDate').value || '',
        to: document.getElementById('toDate').value || ''
    });
    
    const ips = await api(`/api/logs/group-by-ip?${params}`);
    if (!ips) return;
    
    const tbody = document.querySelector('#topIpsTable tbody');
    if (ips.length === 0) {
        tbody.innerHTML = '<tr class="empty-row"><td colspan="3">Нет данных</td></tr>';
    } else {
        const total = ips.reduce((sum, ip) => sum + ip.count, 0);
        tbody.innerHTML = ips.map(ip => {
            const percent = ((ip.count / total) * 100).toFixed(1);
            return `<tr>
                <td>${ip.ip}</td>
                <td>${ip.count}</td>
                <td>
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <div style="flex: 1; height: 6px; background: #e5e7eb; border-radius: 3px; overflow: hidden;">
                            <div style="width: ${percent}%; height: 100%; background: #6366f1; border-radius: 3px;"></div>
                        </div>
                        <span style="color: #6b7280; font-size: 12px;">${percent}%</span>
                    </div>
                </td>
            </tr>`;
        }).join('');
    }
    
    document.getElementById('uniqueIps').textContent = ips.length;
}

// Load by date
async function loadByDate() {
    const params = new URLSearchParams({
        from: document.getElementById('fromDate').value || '',
        to: document.getElementById('toDate').value || ''
    });
    
    const data = await api(`/api/logs/group-by-date?${params}`);
    if (!data) return;
    
    const tbody = document.querySelector('#dateTable tbody');
    if (data.length === 0) {
        tbody.innerHTML = '<tr class="empty-row"><td colspan="3">Нет данных</td></tr>';
    } else {
        const maxCount = Math.max(...data.map(d => d.count));
        tbody.innerHTML = data.map(d => {
            const width = maxCount > 0 ? ((d.count / maxCount) * 100).toFixed(0) : 0;
            return `<tr>
                <td>${d.date}</td>
                <td>${d.count}</td>
                <td>
                    <div style="height: 6px; background: #e5e7eb; border-radius: 3px; overflow: hidden;">
                        <div style="width: ${width}%; height: 100%; background: #10b981; border-radius: 3px;"></div>
                    </div>
                </td>
            </tr>`;
        }).join('');
    }
}

// Load unique IPs
async function loadIps() {
    const ips = await api('/api/unique-ips');
    if (!ips) return;
    
    const select = document.getElementById('ipSelect');
    select.innerHTML = '<option value="">Все IP</option>' + 
        ips.map(ip => `<option value="${ip}">${ip}</option>`).join('');
}

// Parse logs
async function parseLogs() {
    const progressContainer = document.getElementById('progressContainer');
    const progressBar = document.getElementById('progressBar');
    const progressText = document.getElementById('progressText');
    
    progressContainer.classList.remove('hidden');
    progressBar.style.width = '30%';
    progressText.textContent = 'Парсинг...';
    
    try {
        const data = await api('/api/parse', { method: 'POST' });
        progressBar.style.width = '100%';
        
        if (data && data.success) {
            progressText.textContent = `Распарсено: ${data.parsed}`;
            showMessage(`Успешно: ${data.parsed} записей`, 'success');
            setTimeout(() => {
                progressContainer.classList.add('hidden');
                loadAll();
            }, 1000);
        } else {
            progressText.textContent = 'Ошибка парсинга';
            showMessage(data?.error || 'Ошибка', 'error');
        }
    } catch (error) {
        progressText.textContent = 'Ошибка подключения';
        showMessage('Ошибка подключения', 'error');
    }
}

async function loadAll() {
    await Promise.all([loadLogs(), loadTopIps(), loadByDate(), loadIps()]);
}

// Init
document.addEventListener('DOMContentLoaded', () => {
    checkAuth();
    document.getElementById('parseBtn').addEventListener('click', parseLogs);
    document.getElementById('applyFiltersBtn').addEventListener('click', loadAll);
    
    document.querySelectorAll('#fromDate, #toDate, #ipSelect').forEach(el => {
        el.addEventListener('change', loadAll);
    });
    
    document.querySelectorAll('#ipFilter, #keyword').forEach(el => {
        el.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') loadAll();
        });
    });
});