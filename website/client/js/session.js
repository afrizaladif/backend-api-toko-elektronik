// ======================================
// JWT AUTO LOGOUT
// ======================================

const SESSION_LOGIN_URL = '/';

let jwtLogoutTimer = null;
let isLoggingOut = false;

// ======================================
// MENGHAPUS SESI
// ======================================

function logoutExpiredSession(message) {
  if (isLoggingOut) return;

  isLoggingOut = true;

  if (jwtLogoutTimer) {
    clearTimeout(jwtLogoutTimer);
    jwtLogoutTimer = null;
  }

  // Hapus seluruh sesi pengguna
  localStorage.removeItem('access_token');
  localStorage.removeItem('user');
  localStorage.removeItem('user_email');

  // Buat popup
  const overlay = document.createElement('div');

  overlay.id = 'sessionExpiredModal';

  overlay.innerHTML = `
    <div class="session-modal">
      <div class="session-icon">
        <i class="fa-solid fa-clock"></i>
      </div>

      <h2>Sesi Login Berakhir</h2>

      <p>
        ${message || 'Masa berlaku sesi login kamu telah habis.'}
        Silakan login kembali untuk melanjutkan aktivitas.
      </p>

      <div class="session-security">
        <i class="fa-solid fa-shield-halved"></i>
        <span>Keamanan akun tetap terlindungi.</span>
      </div>

      <button id="sessionLoginButton">
        Login Kembali
      </button>
    </div>
  `;

  document.body.appendChild(overlay);

  // Arahkan ke login setelah tombol ditekan
  document
    .getElementById('sessionLoginButton')
    .addEventListener('click', () => {
      window.location.replace('/');
    });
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
    logoutExpiredSession();
    return false;
  }

  return true;
}

// ======================================
// MENJADWALKAN AUTO LOGOUT
// ======================================

function scheduleJwtLogout() {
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

  // setTimeout memiliki batas maksimum sekitar 24,8 hari.
  // Jika token lebih lama, jadwalkan pemeriksaan bertahap.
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
  if (!document.hidden) {
    if (validateCurrentSession()) {
      scheduleJwtLogout();
    }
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
// LOGOUT MANUAL
// ======================================

document.addEventListener('DOMContentLoaded', () => {
  const logoutButton = document.getElementById('logoutButton');

  if (logoutButton) {
    logoutButton.addEventListener('click', () => {
      logoutExpiredSession('Kamu berhasil logout.');
    });
  }
});

// ======================================
// CEK PERUBAHAN SESI DARI TAB LAIN
// ======================================

window.addEventListener('storage', (event) => {
  if (event.key === 'access_token' || event.key === 'user') {
    if (!localStorage.getItem('access_token')) {
      logoutExpiredSession('Sesi login telah berakhir. Silakan login kembali.');
    }
  }
});
