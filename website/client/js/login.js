// ======================================
// KONFIGURASI API
// ======================================

const API_BASE_URL = 'http://127.0.0.1:5000';

const DASHBOARD_URL = {
  admin: '/dashboard',
  customer: '/dashboard',
};

const LOGIN_URL = '/';

// ======================================
// ELEMEN HTML
// ======================================

const loginForm = document.getElementById('loginForm');
const loginButton = document.getElementById('loginButton');
const loginMessage = document.getElementById('loginMessage');

// ======================================
// MENGHAPUS DATA SESI
// ======================================

function clearSession() {
  localStorage.removeItem('access_token');
  localStorage.removeItem('user');
  localStorage.removeItem('user_email');
}

// ======================================
// MEMBACA PAYLOAD JWT
// ======================================

function decodeJwtPayload(token) {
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
// MEMERIKSA JWT EXPIRED
// ======================================

function isTokenValid(token) {
  if (!token || typeof token !== 'string') {
    return false;
  }

  const payload = decodeJwtPayload(token);

  if (!payload || typeof payload.exp !== 'number') {
    return false;
  }

  return payload.exp * 1000 > Date.now();
}

// ======================================
// MENAMPILKAN PESAN
// ======================================

function showMessage(type, message) {
  if (!loginMessage) return;

  loginMessage.className = `message ${type}`;
  loginMessage.textContent = String(message);
}

// ======================================
// REDIRECT BERDASARKAN ROLE
// ======================================

function redirectByRole(role) {
  const dashboardUrl = DASHBOARD_URL[role];

  if (!dashboardUrl) {
    throw new Error('Role pengguna tidak dikenali.');
  }

  window.location.replace(dashboardUrl);
}

// ======================================
// CEK SESI KETIKA LOGIN PAGE DIBUKA
// ======================================

function checkExistingSession() {
  const token = localStorage.getItem('access_token');
  const storedUser = localStorage.getItem('user');

  if (!token && !storedUser) {
    return;
  }

  if (!token || !storedUser) {
    clearSession();
    return;
  }

  try {
    const user = JSON.parse(storedUser);

    if (
      !isTokenValid(token) ||
      !user ||
      !['admin', 'customer'].includes(user.role)
    ) {
      clearSession();
      return;
    }

    redirectByRole(user.role);
  } catch (error) {
    console.error('Sesi tidak valid:', error);
    clearSession();
  }
}

// ======================================
// VALIDASI ELEMEN LOGIN
// ======================================

if (!loginForm || !loginButton || !loginMessage) {
  console.error('Elemen login tidak ditemukan. Periksa login.html.');
} else {
  checkExistingSession();

  // ======================================
  // PROSES LOGIN
  // ======================================

  loginForm.addEventListener('submit', async (event) => {
    event.preventDefault();

    const emailInput = document.getElementById('email');
    const passwordInput = document.getElementById('password');

    if (!emailInput || !passwordInput) {
      showMessage('error', 'Form login tidak lengkap.');
      return;
    }

    const email = emailInput.value.trim();
    const password = passwordInput.value;

    if (!email || !password) {
      showMessage('error', 'Email dan password wajib diisi.');
      return;
    }

    loginButton.disabled = true;
    loginButton.textContent = 'Sedang login...';

    loginMessage.className = 'message hidden';

    // Hapus sesi lama sebelum login baru
    clearSession();

    try {
      const response = await fetch(`${API_BASE_URL}/api/login`, {
        method: 'POST',

        headers: {
          'Content-Type': 'application/json',
          'X-CORS-Test': 'true',
        },

        body: JSON.stringify({
          email,
          password,
        }),
      });

      const responseText = await response.text();

      let data;

      try {
        data = JSON.parse(responseText);
      } catch {
        throw new Error('Respons backend bukan JSON yang valid.');
      }

      if (response.status === 429) {
        const retryAfter = Number(
          data.retry_after || response.headers.get('Retry-After') || 60,
        );

        let waktuTunggu;

        if (retryAfter < 60) {
          waktuTunggu = `${retryAfter} detik`;
        } else {
          const menit = Math.ceil(retryAfter / 60);
          waktuTunggu = `${menit} menit`;
        }

        throw new Error(
          `Terlalu banyak percobaan login. Silakan coba kembali dalam ${waktuTunggu}.`,
        );
      }

      // ======================================
      // MENANGANI ERROR LAINNYA
      // ======================================

      if (!response.ok) {
        throw new Error(
          data.message ||
            data.error ||
            `Login gagal. HTTP Status: ${response.status}`,
        );
      }

      // ======================================
      // VALIDASI TOKEN
      // ======================================

      const token = data.access_token;

      if (!token || typeof token !== 'string') {
        throw new Error('JWT tidak ditemukan pada respons backend.');
      }

      if (!isTokenValid(token)) {
        throw new Error('Token tidak valid atau sudah kedaluwarsa.');
      }

      // ======================================
      // VALIDASI DATA USER
      // ======================================

      const user = data.user;

      if (!user || !user.role || !(user.id || user.id_user)) {
        throw new Error('Informasi pengguna tidak lengkap.');
      }

      if (!['admin', 'customer'].includes(user.role)) {
        throw new Error('Role pengguna tidak dikenali.');
      }

      // ======================================
      // SIMPAN SESI
      // ======================================

      localStorage.setItem('access_token', token);
      localStorage.setItem('user', JSON.stringify(user));
      localStorage.setItem('user_email', user.email || email);

      // ======================================
      // LOGIN BERHASIL
      // ======================================

      showMessage('success', 'Login berhasil! Mengarahkan ke dashboard...');

      loginButton.textContent = 'Login Berhasil';

      redirectByRole(user.role);
    } catch (error) {
      console.error('Login Error:', error);

      clearSession();

      showMessage(
        'error',
        error.message || 'Terjadi kesalahan saat menghubungi backend.',
      );
    } finally {
      if (!localStorage.getItem('access_token')) {
        loginButton.disabled = false;
        loginButton.textContent = 'Login ke Dashboard';
      }
    }
  });
}

// ======================================
// TOGGLE PASSWORD VISIBILITY
// ======================================

const passwordInput = document.getElementById('password');
const togglePassword = document.getElementById('togglePassword');

// ======================================
// MEMBUAT IKON SVG SECARA AMAN
// ======================================

function createEyeIcon(isHidden) {
  const namespace = 'http://www.w3.org/2000/svg';

  const svg = document.createElementNS(namespace, 'svg');

  svg.setAttribute('width', '20');
  svg.setAttribute('height', '20');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('fill', 'none');
  svg.setAttribute('stroke', 'currentColor');
  svg.setAttribute('stroke-width', '2');
  svg.setAttribute('stroke-linecap', 'round');
  svg.setAttribute('stroke-linejoin', 'round');

  const paths = isHidden
    ? [
        [
          'path',
          {
            d: 'M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7-10-7-10-7Z',
          },
        ],
        ['circle', { cx: '12', cy: '12', r: '3' }],
      ]
    : [
        ['path', { d: 'm3 3 18 18' }],
        ['path', { d: 'M10.6 10.6a2 2 0 0 0 2.8 2.8' }],
        [
          'path',
          {
            d: 'M9.9 5.2A10.8 10.8 0 0 1 12 5c6.4 0 10 7 10 7s-3.6 7-10 7c-1.4 0-2.7-.3-3.8-.8',
          },
        ],
      ];

  paths.forEach(([tag, attributes]) => {
    const element = document.createElementNS(namespace, tag);

    Object.entries(attributes).forEach(([key, value]) => {
      element.setAttribute(key, value);
    });

    svg.appendChild(element);
  });

  return svg;
}

// ======================================
// EVENT TOGGLE PASSWORD
// ======================================

if (passwordInput && togglePassword) {
  // Ikon awal: mata terbuka
  togglePassword.replaceChildren(createEyeIcon(false));

  togglePassword.addEventListener('click', function () {
    const isHidden = passwordInput.type === 'password';

    passwordInput.type = isHidden ? 'text' : 'password';

    // Mengganti ikon tanpa menggunakan innerHTML
    this.replaceChildren(createEyeIcon(isHidden));

    this.setAttribute(
      'aria-label',
      isHidden ? 'Sembunyikan password' : 'Tampilkan password',
    );

    this.setAttribute('aria-pressed', String(isHidden));
  });
}
