// ======================================
// MENAMPILKAN INFORMASI PENGGUNA
// ======================================

function loadUserInfo() {
  const userNameElement = document.getElementById('userName');

  if (!userNameElement) return;

  try {
    const storedUser = localStorage.getItem('user');

    if (!storedUser) {
      userNameElement.textContent = 'Pengguna';
      console.warn('Data pengguna belum tersimpan.');
      return;
    }

    const userData = JSON.parse(storedUser);

    // Mengantisipasi struktur response bertingkat
    const user = userData.user || userData.data || userData;

    const namaPengguna =
      user.username ||
      user.nama ||
      user.nama_user ||
      user.nama_lengkap ||
      user.name ||
      user.email ||
      localStorage.getItem('user_email');

    userNameElement.textContent = String(namaPengguna || 'Pengguna');

    console.log('Informasi pengguna berhasil dimuat.');
  } catch (error) {
    console.error('Gagal membaca data pengguna:', error);
    userNameElement.textContent = 'Pengguna';
  }
}

// ======================================
// NAVIGASI BERDASARKAN ROLE
// ======================================

function loadRoleNavigation() {
  const adminOnlyLinks = document.querySelectorAll('[data-admin-only]');

  if (!adminOnlyLinks.length) return;

  try {
    const storedUser = localStorage.getItem('user');
    const userData = storedUser ? JSON.parse(storedUser) : null;
    const user = userData?.user || userData?.data || userData;

    if (user && user.role === 'admin') {
      adminOnlyLinks.forEach((link) => {
        link.hidden = false;
      });
    } else {
      adminOnlyLinks.forEach((link) => link.remove());
    }
  } catch (error) {
    console.error('Gagal membaca role pengguna:', error);
    adminOnlyLinks.forEach((link) => link.remove());
  }
}

// ======================================
// INISIALISASI INFORMASI PENGGUNA
// ======================================

document.addEventListener('DOMContentLoaded', function () {
  loadUserInfo();
  loadRoleNavigation();
});

// ======================================
// JWT AUTO LOGOUT
// ======================================

const SESSION_LOGIN_URL = '/';

let jwtLogoutTimer = null;
let isLoggingOut = false;

// ======================================
// MEMBUAT ELEMEN HTML SECARA AMAN
// ======================================

function createElement(tag, className, text) {
  const element = document.createElement(tag);

  if (className) {
    element.className = className;
  }

  if (text !== undefined && text !== null) {
    element.textContent = String(text);
  }

  return element;
}

// ======================================
// MENGHAPUS SESI
// ======================================

function clearUserSession() {
  localStorage.removeItem('access_token');
  localStorage.removeItem('user');
  localStorage.removeItem('user_email');

  sessionStorage.removeItem('access_token');
}

// ======================================
// LOGOUT MANUAL
// ======================================

function manualLogout() {
  if (jwtLogoutTimer) {
    clearTimeout(jwtLogoutTimer);
    jwtLogoutTimer = null;
  }

  clearUserSession();

  window.location.replace(SESSION_LOGIN_URL);
}

// ======================================
// MEMBUAT POPUP SESSION EXPIRED
// ======================================

function createSessionExpiredModal() {
  const overlay = createElement('div');
  overlay.id = 'sessionExpiredModal';

  const modal = createElement('div', 'session-modal');

  const heading = createElement('h2', '', 'Sesi Login Berakhir');

  const message = createElement('p');
  message.id = 'sessionExpiredMessage';

  const security = createElement('div', 'session-security');

  const icon = createElement('i', 'fa-solid fa-shield-halved');

  const securityText = createElement(
    'span',
    '',
    'Keamanan akun tetap terlindungi.',
  );

  security.append(icon, securityText);

  const loginButton = createElement('button', '', 'Login Kembali');

  loginButton.type = 'button';
  loginButton.id = 'sessionLoginButton';

  loginButton.addEventListener('click', () => {
    window.location.replace(SESSION_LOGIN_URL);
  });

  modal.append(heading, message, security, loginButton);

  overlay.appendChild(modal);

  return overlay;
}

// ======================================
// POPUP SESSION EXPIRED
// ======================================

function logoutExpiredSession(message) {
  if (isLoggingOut) return;

  isLoggingOut = true;

  if (jwtLogoutTimer) {
    clearTimeout(jwtLogoutTimer);
    jwtLogoutTimer = null;
  }

  clearUserSession();

  let overlay = document.getElementById('sessionExpiredModal');

  if (!overlay) {
    overlay = createSessionExpiredModal();
    document.body.appendChild(overlay);
  }

  const messageElement = document.getElementById('sessionExpiredMessage');

  if (messageElement) {
    messageElement.textContent =
      message ||
      'Masa berlaku sesi login kamu telah habis. Silakan login kembali.';
  }

  overlay.hidden = false;

  document.body.style.overflow = 'hidden';
}

// ======================================
// MEMBACA PAYLOAD JWT
// ======================================

function readJwtPayload(token) {
  try {
    const parts = token.split('.');

    if (parts.length !== 3) {
      return null;
    }

    const base64 = parts[1].replace(/-/g, '+').replace(/_/g, '/');

    const paddedBase64 = base64.padEnd(Math.ceil(base64.length / 4) * 4, '=');

    const binary = atob(paddedBase64);

    const bytes = Uint8Array.from(binary, (character) =>
      character.charCodeAt(0),
    );

    return JSON.parse(new TextDecoder().decode(bytes));
  } catch (error) {
    console.error('Gagal membaca JWT:', error);
    return null;
  }
}

// ======================================
// MEMERIKSA JWT
// ======================================

function validateCurrentSession() {
  if (isLoggingOut) return false;

  const token = localStorage.getItem('access_token');

  if (!token) {
    logoutExpiredSession('Sesi login tidak ditemukan. Silakan login kembali.');

    return false;
  }

  const payload = readJwtPayload(token);

  if (!payload || typeof payload.exp !== 'number') {
    logoutExpiredSession('Token tidak valid. Silakan login kembali.');

    return false;
  }

  const expirationTime = payload.exp * 1000;

  if (Date.now() >= expirationTime) {
    logoutExpiredSession('Masa berlaku sesi login kamu telah habis.');

    return false;
  }

  return true;
}

// ======================================
// MENJADWALKAN AUTO LOGOUT
// ======================================

function scheduleJwtLogout() {
  if (isLoggingOut) return;

  const token = localStorage.getItem('access_token');

  if (!token) {
    logoutExpiredSession();
    return;
  }

  const payload = readJwtPayload(token);

  if (!payload || typeof payload.exp !== 'number') {
    logoutExpiredSession('Token tidak valid. Silakan login kembali.');

    return;
  }

  const remainingTime = payload.exp * 1000 - Date.now();

  if (remainingTime <= 0) {
    logoutExpiredSession();
    return;
  }

  if (jwtLogoutTimer) {
    clearTimeout(jwtLogoutTimer);
  }

  // Batas maksimum setTimeout sekitar 24,8 hari
  const timeout = Math.min(remainingTime, 2147483647);

  jwtLogoutTimer = setTimeout(() => {
    if (validateCurrentSession()) {
      scheduleJwtLogout();
    }
  }, timeout);

  console.log(
    'JWT akan kedaluwarsa:',
    new Date(payload.exp * 1000).toLocaleString('id-ID'),
  );
}

// ======================================
// CEK KETIKA DASHBOARD DIBUKA
// ======================================

if (validateCurrentSession()) {
  scheduleJwtLogout();
}

// ======================================
// CEK KETIKA TAB KEMBALI AKTIF
// ======================================

document.addEventListener('visibilitychange', () => {
  if (!document.hidden && validateCurrentSession()) {
    scheduleJwtLogout();
  }
});

// ======================================
// CEK KETIKA BROWSER KEMBALI FOKUS
// ======================================

window.addEventListener('focus', () => {
  if (validateCurrentSession()) {
    scheduleJwtLogout();
  }
});

// ======================================
// CEK KETIKA HALAMAN DIPULIHKAN
// ======================================

window.addEventListener('pageshow', () => {
  if (validateCurrentSession()) {
    scheduleJwtLogout();
  }
});

// ======================================
// MEMBUAT POPUP KONFIRMASI LOGOUT
// ======================================

function createLogoutConfirmModal() {
  const overlay = createElement('div', 'logout-modal');
  overlay.id = 'logoutConfirmModal';

  const content = createElement('div', 'logout-modal-content');

  const heading = createElement('h2', '', 'Konfirmasi Logout');

  const paragraph = createElement(
    'p',
    '',
    'Apakah kamu yakin ingin keluar dari akun ini?',
  );

  const actions = createElement('div', 'logout-modal-actions');

  const cancelButton = createElement('button', '', 'Batal');

  cancelButton.type = 'button';
  cancelButton.id = 'cancelLogout';

  const confirmButton = createElement('button', '', 'Ya, Logout');

  confirmButton.type = 'button';
  confirmButton.id = 'confirmLogout';

  // Tombol Batal
  cancelButton.addEventListener('click', () => {
    overlay.remove();
  });

  // Tombol Konfirmasi Logout
  confirmButton.addEventListener('click', () => {
    manualLogout();
  });

  actions.append(cancelButton, confirmButton);

  content.append(heading, paragraph, actions);

  overlay.appendChild(content);

  // Tutup ketika klik area luar popup
  overlay.addEventListener('click', (event) => {
    if (event.target === overlay) {
      overlay.remove();
    }
  });

  // Tutup menggunakan Escape
  const handleEscape = (event) => {
    if (event.key === 'Escape') {
      overlay.remove();
      document.removeEventListener('keydown', handleEscape);
    }
  };

  document.addEventListener('keydown', handleEscape);

  return overlay;
}

// ======================================
// LOGOUT MANUAL DENGAN POPUP
// ======================================

document.addEventListener('DOMContentLoaded', () => {
  const logoutButton = document.getElementById('logoutButton');

  if (!logoutButton) return;

  logoutButton.addEventListener('click', (event) => {
    event.preventDefault();

    // Cegah popup duplikat
    if (document.getElementById('logoutConfirmModal')) {
      return;
    }

    const overlay = createLogoutConfirmModal();

    document.body.appendChild(overlay);
  });
});

// ======================================
// CEK PERUBAHAN SESI DARI TAB LAIN
// ======================================

window.addEventListener('storage', (event) => {
  if (event.key === 'access_token' || event.key === 'user') {
    if (!localStorage.getItem('access_token')) {
      logoutExpiredSession('Sesi login telah berakhir. Silakan login kembali.');
    } else if (validateCurrentSession()) {
      scheduleJwtLogout();
    }
  }
});

console.log('JWT Auto Logout berhasil diinisialisasi.');
